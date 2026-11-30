import { AST_NODE_TYPES, ASTUtils, TSESLint } from '@typescript-eslint/utils';
import type { TSESTree } from '@typescript-eslint/utils';

type Group = 'inputs' | 'outputs' | 'injections' | 'signals';
type Field = TSESTree.PropertyDefinition;
type MessageId = 'splitGroup' | 'missingBlankLine';

const groupByImport = new Map<string, Group>([
  ['@angular/core:Input', 'inputs'],
  ['@angular/core:input', 'inputs'],
  ['@angular/core:model', 'inputs'],
  ['@angular/core:Output', 'outputs'],
  ['@angular/core:output', 'outputs'],
  ['@angular/core:inject', 'injections'],
  ['@angular/core:signal', 'signals'],
  ['@angular/core:computed', 'signals'],
  ['@angular/core:linkedSignal', 'signals'],
  ['@angular/core/rxjs-interop:outputFromObservable', 'outputs'],
  ['@angular/core/rxjs-interop:toSignal', 'signals'],
]);

const angularFieldGroups: TSESLint.RuleModule<MessageId> = {
  meta: {
    type: 'layout',
    schema: [],
    fixable: 'whitespace',
    messages: {
      splitGroup: 'Keep Angular {{group}} together in one group.',
      missingBlankLine: 'Separate different field groups with a blank line.',
    },
  },
  defaultOptions: [],
  create(context) {
    const { sourceCode } = context;
    const newline = sourceCode.text.includes('\r\n') ? '\r\n' : '\n';

    function groupForReference(
      reference: TSESTree.Expression,
      namespaceMember?: string,
    ): Group | undefined {
      if (reference.type !== AST_NODE_TYPES.Identifier) return undefined;

      const binding = ASTUtils.findVariable(
        sourceCode.getScope(reference),
        reference,
      );
      for (const definition of binding?.defs ?? []) {
        if (definition.type !== TSESLint.Scope.DefinitionType.ImportBinding)
          continue;
        const { node, parent } = definition;
        if (
          parent.type !== AST_NODE_TYPES.ImportDeclaration ||
          parent.importKind === 'type'
        )
          continue;

        if (
          node.type === AST_NODE_TYPES.ImportSpecifier &&
          node.importKind !== 'type' &&
          namespaceMember === undefined
        ) {
          const imported =
            node.imported.type === AST_NODE_TYPES.Identifier
              ? node.imported.name
              : node.imported.value;
          return groupByImport.get(`${parent.source.value}:${imported}`);
        }
        if (
          node.type === AST_NODE_TYPES.ImportNamespaceSpecifier &&
          namespaceMember !== undefined
        ) {
          return groupByImport.get(`${parent.source.value}:${namespaceMember}`);
        }
      }
      return undefined;
    }

    function groupForCall(expression: TSESTree.Expression): Group | undefined {
      if (expression.type !== AST_NODE_TYPES.CallExpression) return undefined;
      const { callee } = expression;
      const reference =
        callee.type === AST_NODE_TYPES.MemberExpression &&
        !callee.computed &&
        callee.property.type === AST_NODE_TYPES.Identifier &&
        callee.property.name === 'required'
          ? callee.object
          : callee;

      if (
        reference.type === AST_NODE_TYPES.MemberExpression &&
        !reference.computed &&
        reference.property.type === AST_NODE_TYPES.Identifier
      ) {
        return groupForReference(reference.object, reference.property.name);
      }
      return groupForReference(reference);
    }

    function groupForField(field: Field): Group | undefined {
      for (const decorator of field.decorators) {
        const group = groupForCall(decorator.expression);
        if (group === 'inputs' || group === 'outputs') return group;
      }
      return field.value ? groupForCall(field.value) : undefined;
    }

    function checkSpacing(previous: Field, current: Field): void {
      const comments = sourceCode.getTokensBetween(previous, current, {
        includeComments: true,
      });
      const boundaries = [previous, ...comments, current];
      if (
        boundaries.some((boundary, index) => {
          const next = boundaries[index + 1];
          return (
            next &&
            /\r?\n[^\S\r\n]*\r?\n/u.test(
              sourceCode.text.slice(boundary.range[1], next.range[0]),
            )
          );
        })
      )
        return;

      const firstLeadingComment = comments.findIndex(
        (comment) => comment.loc.start.line > previous.loc.end.line,
      );
      const nextIndex =
        firstLeadingComment === -1
          ? boundaries.length - 1
          : firstLeadingComment + 1;
      const before = boundaries[nextIndex - 1];
      const after = boundaries[nextIndex];

      context.report({
        node: current.key,
        messageId: 'missingBlankLine',
        fix(fixer) {
          if (before.loc.end.line !== after.loc.start.line) {
            return fixer.insertTextAfterRange(before.range, newline);
          }
          const indent =
            sourceCode.lines[previous.loc.start.line - 1].match(
              /^[\t ]*/u,
            )?.[0] ?? '';
          return fixer.replaceTextRange(
            [before.range[1], after.range[0]],
            `${newline}${newline}${indent}`,
          );
        },
      });
    }

    return {
      ClassBody(node): void {
        const seen = new Set<Group>();
        let previousField: Field | undefined;
        let previousGroup: Group | undefined;

        for (const member of node.body) {
          if (
            member.type !== AST_NODE_TYPES.PropertyDefinition ||
            member.static
          ) {
            previousField = undefined;
            previousGroup = undefined;
            continue;
          }

          const group = groupForField(member);
          if (group !== previousGroup) {
            if (group && seen.has(group)) {
              context.report({
                node: member.key,
                messageId: 'splitGroup',
                data: { group },
              });
            }
            if (previousField && (group || previousGroup))
              checkSpacing(previousField, member);
          }
          if (group) seen.add(group);
          previousField = member;
          previousGroup = group;
        }
      },
    };
  },
};

export default angularFieldGroups;
