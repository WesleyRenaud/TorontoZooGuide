import { JsSourceText } from './jsSourceText.js';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestStructureStyle {
   static checkStructure(relativePath, source) {
      const violations = [];

      const describeMatch = source.match(/\btest\.describe\s*\(|(?<![\w.])describe\s*\(/);
      if (describeMatch) {
         const index = describeMatch.index ?? source.search(/\b(?:test\.)?describe\s*\(/);
         violations.push(FormatString.formatString(LintStrings.lint.messages.describeNotAllowed, {
            path: relativePath,
            line: JsSourceText.lineNumberAtIndex(source, index),
         }));
      }

      const lines = source.split('\n');
      let seenTest = false;
      let depth = 0;

      lines.forEach((line, index) => {
         const lineNumber = index + 1;
         const trimmed = line.trim();
         const isTopLevel = depth === 0;

         for (const character of line) {
            if (character === '{') {
               depth += 1;
            } else if (character === '}') {
               depth = Math.max(0, depth - 1);
            }
         }

         if (!isTopLevel || !trimmed || trimmed.startsWith('//')) {
            return;
         }

         if (/^(?:test|it)\s*\(/.test(trimmed)) {
            seenTest = true;
            return;
         }

         if (!seenTest) {
            const helperFn = trimmed.match(/^(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/);
            if (helperFn && !helperFn[1].startsWith('_')) {
               violations.push(FormatString.formatString(LintStrings.lint.messages.helperNeedsUnderscore, {
                  path: relativePath,
                  line: lineNumber,
                  name: helperFn[1],
               }));
            }

            const helperConst = trimmed.match(/^const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\()/);
            if (helperConst && !helperConst[1].startsWith('_')) {
               violations.push(FormatString.formatString(LintStrings.lint.messages.helperNeedsUnderscore, {
                  path: relativePath,
                  line: lineNumber,
                  name: helperConst[1],
               }));
            }

            return;
         }

         if (/^installDomTestHooks\s*\(/.test(trimmed)
            || /^(?:beforeEach|afterEach|before|after)\s*\(/.test(trimmed)) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.setupHooksBeforeTests, {
               path: relativePath,
               line: lineNumber,
            }));
            return;
         }

         if (/^(?:async\s+)?function\s+/.test(trimmed)
            || /^const\s+[A-Za-z_$][\w$]*\s*=\s*(?:async\s*)?(?:function\b|\()/.test(trimmed)
            || /^(?:const|let)\s+[A-Za-z_$][\w$]*\s*=/.test(trimmed)) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.helpersBeforeTestCases, {
               path: relativePath,
               line: lineNumber,
            }));
         }
      });

      return violations;
   }
}
