import { mkdir, mkdtemp, readFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  backendPython,
  changedFiles,
  finishLintChecks,
  git,
  runCheck,
  sourcePath,
  writeFormatting,
  type FormatResult,
  type PendingFormatting,
} from './shared.mts';

export async function formatBackend(
  root: string,
  cache: string,
  python: string = backendPython(root),
): Promise<FormatResult> {
  await mkdir(cache, { recursive: true });
  const pending: PendingFormatting[] = [];
  const checked: string[] = [];
  for (const name of changedFiles(root, 'backend/')) {
    if (
      !/\.pyi?$/.test(name) ||
      /\/(?:\.venv|\.codex-validation|__pycache__|\.pytest_cache[^/]*|\.pytest_tmp[^/]*)\//.test(
        name,
      )
    )
      continue;
    const path = await sourcePath(root, 'backend', name);
    if (!path) continue;
    const original = await readFile(path, 'utf8');
    const output = await runCheck(
      join(root, 'backend'),
      'Backend Black formatting',
      [
        '-X',
        'utf8',
        '-m',
        'black',
        '--config',
        join(root, 'backend/pyproject.toml'),
        '--quiet',
        '--stdin-filename',
        path,
        '-',
      ],
      join(cache, 'format.log'),
      120_000,
      { executable: python, input: original },
    );
    const newline = original.match(/\r?\n/)?.[0] ?? '\n';
    const formatted = output.replace(/\r?\n/g, newline);
    checked.push(name);
    if (original !== formatted) pending.push({ name, path, original, formatted });
  }
  return { checked, formatted: await writeFormatting(pending) };
}

export async function runBackendPytest(
  root: string,
  cache: string,
  python: string = backendPython(root),
): Promise<void> {
  await mkdir(cache, { recursive: true });
  const artifacts = await mkdtemp(join(cache, 'pytest-'));
  await runCheck(
    join(root, 'backend'),
    'Backend pytest',
    [
      '-m',
      'pytest',
      `--basetemp=${join(artifacts, 'tmp')}`,
      '-o',
      `cache_dir=${join(artifacts, 'cache')}`,
    ],
    join(cache, 'pytest.log'),
    300_000,
    { executable: python },
  );
}

async function lintBackendAst(root: string, cache: string, python: string): Promise<void> {
  const files = git(root, [
    'ls-files', '--cached', '--others', '--exclude-standard', '--deduplicate', '-z', '--', 'backend/',
  ]).filter((name) => name.endsWith('.py')).sort();
  const sources = await Promise.all(files.map((name) => sourcePath(root, 'backend', name)));
  await runCheck(
    root,
    'Backend AST lint',
    ['-B', '-X', 'utf8', 'backend/scripts/lint_ast.py'],
    join(cache, 'lint.log'),
    120_000,
    { executable: python, input: files.filter((_, index) => sources[index] !== null).join('\0') },
  );
}

export async function lintBackend(
  root: string,
  cache: string,
  python: string = backendPython(root),
): Promise<void> {
  await mkdir(cache, { recursive: true });
  await finishLintChecks([
    runCheck(
      root,
      'Backend Ruff lint',
      ['-m', 'ruff', 'check', '--no-fix', '--no-cache', '--output-format', 'concise', 'backend'],
      join(cache, 'ruff.log'),
      120_000,
      { executable: python },
    ),
    lintBackendAst(root, cache, python),
  ]);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const command = process.argv[2];
  if (process.argv.length !== 3 || !['--format', '--lint', '--test'].includes(command))
    throw new Error('Usage: node .agents/validation/backend.mts --format|--lint|--test');
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
  const cache = join(root, '.codex-validation/backend/manual');
  try {
    if (command === '--lint') {
      await lintBackend(root, cache);
      process.stdout.write('Backend lint passed.\n');
    } else if (command === '--test') {
      await runBackendPytest(root, join(root, '.codex-validation/tests/manual'));
      process.stdout.write('Backend pytest passed.\n');
    } else {
      const result = await formatBackend(root, cache);
      process.stdout.write(
        `Checked ${result.checked.length} changed Python files; formatted ${result.formatted.length}.\n`,
      );
      for (const name of result.formatted) process.stdout.write(`${name}\n`);
    }
  } catch (error: unknown) {
    process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`);
    process.exitCode = 1;
  }
}
