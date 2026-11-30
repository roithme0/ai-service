import assert from 'node:assert/strict';
import { test } from 'node:test';
import { TSESLint } from '@typescript-eslint/utils';
import tseslint from 'typescript-eslint';
import aiService from './index.mts';

const linter = new TSESLint.Linter();
const ruleId = 'ai-service/angular-field-groups';
const config = {
  files: ['**/*.ts'],
  languageOptions: { parser: tseslint.parser },
  plugins: { 'ai-service': aiService },
  rules: { [ruleId]: 'error' },
} satisfies TSESLint.FlatConfig.Config;
const filename = 'example.ts';

void test('reports resumed injection and signal groups without moving fields', () => {
  const code = `import { inject, signal, computed } from '@angular/core';
class Example {
  private route = inject(Route);
  readonly value = signal(0);
  private router = inject(Router);
  private id = 0;
  readonly doubled = computed(() => this.value() * 2);
}`;
  assert.deepEqual(
    linter
      .verify(code, config, filename)
      .map(({ line, messageId }) => [line, messageId]),
    [
      [4, 'missingBlankLine'],
      [5, 'splitGroup'],
      [5, 'missingBlankLine'],
      [6, 'missingBlankLine'],
      [7, 'splitGroup'],
      [7, 'missingBlankLine'],
    ],
  );
  const result = linter.verifyAndFix(code, config, { filename });
  assert.deepEqual(
    result.messages.map(({ messageId }) => messageId),
    ['splitGroup', 'splitGroup'],
  );
  assert.equal(result.output.replaceAll('\n\n', '\n'), code);
});

void test('recognizes aliased and namespace imports, decorators and signal variants', () => {
  const code = `import { input as incoming, Output as LegacyOutput } from '@angular/core';
import * as ng from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
class Example {
  title = incoming.required<string>();
  value = ng.model.required<string>();

  @LegacyOutput() confirmed: unknown;
  cancelled = ng.output<void>();

  count = ng.signal(0);
  derived = ng.computed(() => this.count());
  linked = ng.linkedSignal(() => this.count());
  observed = toSignal(stream);
}`;
  assert.deepEqual(linter.verify(code, config, filename), []);
  assert.equal(
    linter
      .verify(code.replaceAll('\n\n', '\n'), config, filename)
      .filter(({ messageId }) => messageId === 'missingBlankLine').length,
    2,
  );
});

void test('ignores unrelated imports and locally shadowed Angular APIs', () => {
  const code = `import { inject } from '@angular/core';
import { signal } from './unrelated';
function factory(inject: (token: string) => string) {
  return class {
    first = inject('token');
    second = signal(0);
    third = 0;
  };
}`;
  assert.deepEqual(linter.verify(code, config, filename), []);
});

void test('adds a CRLF blank line before a leading comment and keeps trailing comments in place', () => {
  const code = [
    "import { inject, signal } from '@angular/core';",
    'class Example {',
    '  route = inject(Route); // router state',
    '  /** Count to display. */',
    '  count = signal(0);',
    '}',
  ].join('\r\n');
  const result = linter.verifyAndFix(code, config, { filename });
  assert.equal(result.output, code.replace('state\r\n', 'state\r\n\r\n'));
  assert.deepEqual(result.messages, []);
});
