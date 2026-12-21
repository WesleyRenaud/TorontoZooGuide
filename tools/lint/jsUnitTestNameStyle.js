import { JsSourceText } from './jsSourceText.js';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestNameStyle {
   static FULL_TEST_NAME_RE = new RegExp(LintStrings.lint.fullTestName);

   static SHORT_TEST_NAME_RE = new RegExp(LintStrings.lint.shortTestName);

   static extractTestTitles(source) {
      const titles = [];
      const pattern = /\b(?:it|test)\s*\(\s*(['"`])([\s\S]*?)\1/g;
      let match = pattern.exec(source);

      while (match) {
         titles.push({
            title: match[2],
            index: match.index,
         });
         match = pattern.exec(source);
      }

      return titles;
   }

   static isValidTestTitle(title) {
      if (this.FULL_TEST_NAME_RE.test(title)) {
         return true;
      }

      return this.SHORT_TEST_NAME_RE.test(title);
   }

   static checkTestNames(relativePath, source) {
      const violations = [];

      this.extractTestTitles(source).forEach(({ title, index }) => {
         if (this.isValidTestTitle(title)) {
            return;
         }

         const line = JsSourceText.lineNumberAtIndex(source, index);
         violations.push(FormatString.formatString(LintStrings.lint.messages.jsTestName, {
            path: relativePath,
            line,
            title,
         }));
      });

      return violations;
   }
}
