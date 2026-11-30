import eslint from '@eslint/js';
import { defineConfig, globalIgnores } from 'eslint/config';
import angular from 'angular-eslint';
import globals from 'globals';
import tseslint from 'typescript-eslint';
import { dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import aiService from './eslint-rules/index.mts';

export default defineConfig(
  globalIgnores([
    '**/node_modules/**',
    '**/.angular/**',
    '**/.codex-validation/**',
    'dist/**',
    'out-tsc/**',
    'coverage/**',
    'e2e/test-results/**',
    'playwright-report/**',
    'projects/chat-ui/conversation/src/generated/**',
    'projects/chat-ui/transcription/src/generated/**',
    'projects/image-generation/controller/src/generated/**',
  ]),
  {
    files: ['**/*.{js,cjs,mjs}'],
    extends: [eslint.configs.recommended],
    languageOptions: { globals: globals.node },
  },
  {
    files: ['**/*.{ts,mts,cts}'],
    extends: [
      eslint.configs.recommended,
      tseslint.configs.recommendedTypeChecked,
      angular.configs.tsRecommended,
    ],
    languageOptions: {
      parserOptions: {
        project: './tsconfig.eslint.json',
        tsconfigRootDir: dirname(fileURLToPath(import.meta.url)),
      },
    },
    processor: angular.processInlineTemplates,
    plugins: { 'ai-service': aiService },
    rules: {
      '@typescript-eslint/member-ordering': [
        'error',
        {
          default: ['field', 'constructor', ['accessor', 'get', 'set', 'method']],
          interfaces: 'never',
          typeLiterals: 'never',
        },
      ],
      'ai-service/angular-field-groups': 'error',
    },
  },
  {
    files: ['**/*.html'],
    extends: [angular.configs.templateRecommended, angular.configs.templateAccessibility],
    rules: { '@angular-eslint/template/attributes-order': 'error' },
  },
);
