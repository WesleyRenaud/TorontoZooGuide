import { JsSyntaxTree } from './jsSyntaxTree.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class JsUnitTestStringLiterals {
   static literalPieces(node) {
      if (node.type === 'Literal' && typeof node.value === 'string') {
         return [{ value: node.value, line: node.loc.start.line }];
      }

      if (node.type === 'Literal' && node.regex) {
         return [{ value: node.regex.pattern, line: node.loc.start.line }];
      }

      if (node.type === 'TemplateElement') {
         return [{
            value: node.value.cooked ?? '',
            line: node.loc.start.line,
         }];
      }

      return [];
   }

   static checkMatches(relativePath, source, pattern, oraclePaths, message, helper, isReportable = () => true) {
      if (oraclePaths.has(relativePath)) {
         return [];
      }

      let program;

      try {
         program = JsSyntaxTree.parseModule(source);
      } catch {
         return [];
      }

      const violations = [];
      const matcher = new RegExp(pattern.source, 'g');

      JsSyntaxTree.walk(program, node => {
         this.literalPieces(node).forEach(piece => {
            matcher.lastIndex = 0;

            for (const match of piece.value.matchAll(matcher)) {
               if (!isReportable(match[0])) {
                  continue;
               }

               const line = piece.line + piece.value.slice(0, match.index).split('\n').length - 1;
               violations.push(FormatString.formatString(message, {
                  path: relativePath,
                  line,
                  value: JSON.stringify(match[0]),
                  helper,
               }));
            }
         });
      });

      return violations;
   }
}
