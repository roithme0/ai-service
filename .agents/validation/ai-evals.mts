import { mkdir, mkdtemp } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { backendPython, runCheck } from './shared.mts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
try {
  const base = join(root, '.codex-validation/evals/manual');
  await mkdir(base, { recursive: true });
  const directory = await mkdtemp(join(base, 'run-'));
  const report = join(directory, 'report.json');
  process.stdout.write(`Evaluation report: ${report}\n`);
  const output = await runCheck(
    root,
    'evals',
    ['-m', 'app.evals.conversation_tool_use', '--report', report],
    join(directory, 'execution.log'),
    300_000,
    { executable: backendPython(root) },
  );
  process.stdout.write(output);
} catch (error: unknown) {
  process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`);
  process.exitCode = 1;
}
