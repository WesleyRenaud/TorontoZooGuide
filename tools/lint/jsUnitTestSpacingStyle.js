import { JsSyntaxTree } from './jsSyntaxTree.js';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestSpacingStyle {
   static TEST_FUNCTIONS = ['test', 'it'];
   static BLANK_LINES_BETWEEN_TESTS = 2;

   static checkTestSpacing(relativePath, source) {
      let program;

      try {
         program = JsSyntaxTree.parseModule(source);
      } catch {
         return [];
      }

      const tests = program.body.filter(statement => (
         statement.type === 'ExpressionStatement'
         && statement.expression.type === 'CallExpression'
         && statement.expression.callee.type === 'Identifier'
         && this.TEST_FUNCTIONS.includes(statement.expression.callee.name)
      ));
      const lines = source.split('\n');
      const violations = [];

      tests.slice(1).forEach(current => {
         let start = current.loc.start.line;

         while (start > 1 && lines[start - 2].trim().startsWith('//')) {
            start -= 1;
         }

         let previous = start - 1;

         while (previous > 0 && lines[previous - 1].trim() === '') {
            previous -= 1;
         }

         const blankLineCount = start - previous - 1;

         if (blankLineCount !== this.BLANK_LINES_BETWEEN_TESTS) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.blankLinesBetweenTests, {
               path: relativePath,
               line: start,
               count: blankLineCount,
            }));
         }
      });

      return violations;
   }
}
