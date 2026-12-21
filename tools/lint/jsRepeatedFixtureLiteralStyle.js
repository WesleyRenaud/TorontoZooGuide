import { JsRepeatedFixturePlan } from './jsRepeatedFixturePlan.js';
import { JsSyntaxTree } from './jsSyntaxTree.js';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsRepeatedFixtureLiteralStyle {
   static checkRepeatedFixtureLiterals(relativePath, source) {
      let program;

      try {
         program = JsSyntaxTree.parseModule(source);
      } catch (error) {
         return [FormatString.formatString(LintStrings.lint.messages.syntaxError, {
            path: relativePath,
            error,
         })];
      }

      const violations = [];

      JsRepeatedFixturePlan.repeatedFixturePlan(program).forEach(entry => {
         const move = entry.keeper ? JsRepeatedFixturePlan.keeperMustMove(entry.keeper, entry.literals, program) : false;

         entry.literals.forEach(literal => {
            if (entry.keeper && literal.node === entry.keeper.init && !move) {
               return;
            }

            violations.push(FormatString.formatString(LintStrings.lint.messages.repeatedFixtureLiteral, {
               path: relativePath,
               line: literal.node.loc.start.line,
               value: JSON.stringify(literal.value),
            }));
         });
      });

      return violations;
   }
}
