import { createRequire } from 'node:module';
import { mkdir, readFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  changedFiles,
  fingerprint as contentFingerprint,
  git,
  runCheck,
  sourcePath,
  writeFormatting,
  type FormatResult,
  type PendingFormatting,
  type ValidationPolicy,
  type ValidationProfile,
} from './shared.mts';

const changeInputs = ['frontend/', '.codex/', '.agents/validation/'];

export const frontendRequire = createRequire(
  new URL('../../frontend/package.json', import.meta.url),
);

const policy: ValidationPolicy = {
  label: 'Frontend',
  formatter: 'Prettier',
  success: 'Selected frontend checks passed.',
  retry: 'node .agents/validation/run.mts',
};

export function fingerprint(root: string): Promise<string> {
  return contentFingerprint(
    root,
    [...changeInputs, '.editorconfig'],
    ['frontend/node_modules/.package-lock.json'],
  );
}

export function frontendProfile(
  root: string,
): ValidationProfile {
  return {
    scope: 'frontend',
    policy,
    dependencies: (cache) => ({
      fingerprint: () => fingerprint(root),
      hasChanges: () =>
        git(root, ['status', '--porcelain', '-z', '--', ...changeInputs]).length > 0,
      format: () => formatFrontend(root),
      lint: () => lintFrontend(root, cache),
      test: () => Promise.resolve(),
    }),
  };
}

export async function lintFrontend(root: string, cache: string, fix = false): Promise<void> {
  await mkdir(cache, { recursive: true });
  const frontend = join(root, 'frontend');
  const fixArgs = fix ? ['--fix'] : [];
  const results = await Promise.allSettled([
    runCheck(
      frontend,
      'Frontend ESLint',
      [
        join(frontend, 'node_modules/eslint/bin/eslint.js'),
        '.',
        '../.agents/validation',
        '../.codex',
        '--max-warnings=0',
        ...fixArgs,
      ],
      join(cache, 'lint.log'),
      120_000,
    ),
    runCheck(
      frontend,
      'Frontend Stylelint',
      [
        join(frontend, 'node_modules/stylelint/bin/stylelint.mjs'),
        '{src,projects}/**/*.{css,scss}',
        '--max-warnings=0',
        ...fixArgs,
      ],
      join(cache, 'stylelint.log'),
      120_000,
    ),
  ]);
  const failures = results.flatMap((result) => {
    if (result.status === 'fulfilled') return [];
    const error: unknown = result.reason;
    return [error instanceof Error ? error.message : String(error)];
  });
  if (failures.length) throw new Error(failures.join('\n\n'));
}

async function prepareFormatting(
  root: string,
  candidates: string[],
): Promise<{ checked: string[]; pending: PendingFormatting[] }> {
  const frontend = join(root, 'frontend');
  const prettier = frontendRequire('prettier') as typeof import('prettier');
  const checked: string[] = [];
  const pending: PendingFormatting[] = [];

  for (const name of candidates) {
    const path = await sourcePath(root, 'frontend', name);
    if (!path) continue;
    const info = await prettier.getFileInfo(path, {
      ignorePath: [join(frontend, '.gitignore'), join(frontend, '.prettierignore')],
    });
    if (info.ignored || !info.inferredParser) {
      continue;
    }
    const options = await prettier.resolveConfig(path, { editorconfig: true });
    const original = await readFile(path, 'utf8');
    const formatted = await prettier.format(original, {
      ...options,
      filepath: path,
    });
    checked.push(name);
    if (original !== formatted) {
      pending.push({ path, name, original, formatted });
    }
  }

  return { checked, pending };
}

export async function formatFrontend(root: string): Promise<FormatResult> {
  const candidates = changedFiles(root, 'frontend/');
  if (candidates.length === 0) {
    return { checked: [], formatted: [] };
  }

  const { checked, pending } = await prepareFormatting(root, candidates);
  const formatted = await writeFormatting(pending);
  return { checked, formatted };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const command = process.argv[2];
  if (process.argv.length !== 3 || !['--format', '--lint', '--lint-fix'].includes(command))
    throw new Error('Usage: node .agents/validation/frontend.mts --format|--lint|--lint-fix');
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
  if (command === '--format') {
    const result = await formatFrontend(root);
    process.stdout.write(
      `Checked ${result.checked.length} changed files; formatted ${result.formatted.length}.\n`,
    );
    for (const name of result.formatted) process.stdout.write(`${name}\n`);
  } else {
    try {
      await lintFrontend(root, join(root, '.codex-validation/frontend/manual'), command === '--lint-fix');
      process.stdout.write('Frontend lint passed.\n');
    } catch (error: unknown) {
      process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`);
      process.exitCode = 1;
    }
  }
}
