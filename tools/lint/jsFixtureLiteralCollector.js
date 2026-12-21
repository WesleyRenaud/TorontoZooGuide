import { JsFixtureLiteralKind } from './jsFixtureLiteralKind.js';
import { JsSyntaxTree } from './jsSyntaxTree.js';

export class JsFixtureLiteralCollector {
   static stringValue(node) {
      if (!node) {
         return null;
      }

      if (node.type === 'Literal' && typeof node.value === 'string') {
         return node.value;
      }

      if (node.type === 'TemplateLiteral' && node.expressions.length === 0) {
         return node.quasis[0]?.value.cooked ?? null;
      }

      return null;
   }

   static collectFixtureLiterals(program) {
      const literals = [];
      const skippedAncestors = new Set([
         'ImportDeclaration',
         'ImportExpression',
         'ExportAllDeclaration',
         'ExportNamedDeclaration',
         'TaggedTemplateExpression',
      ]);

      JsSyntaxTree.walk(program, (node, ancestors) => {
         const value = this.stringValue(node);

         if (value == null || !JsFixtureLiteralKind.fixtureLiteralKind(value)) {
            return;
         }

         if (ancestors.some(ancestor => skippedAncestors.has(ancestor.type))) {
            return;
         }

         const parent = ancestors[ancestors.length - 1] ?? null;

         if (this.isTestTitle(node, parent)) {
            return;
         }

         literals.push({
            node,
            value,
            parent,
            ancestors,
         });
      });

      return literals;
   }

   static isTestTitle(node, parent) {
      if (!parent || parent.type !== 'CallExpression' || parent.arguments[0] !== node) {
         return false;
      }

      const callee = parent.callee;
      const name = callee.type === 'Identifier' ? callee.name : null;

      return name === 'test' || name === 'it';
   }
}
