import { JsUnitTestStringLiterals } from './jsUnitTestStringLiterals.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestDateKeyStyle {
   static DATE_KEY_RE = /(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)/g;

   static DATE_KEY_ORACLES = new Set([
      'tests/scripts/visitDates/visitDateValidator.test.mjs',
   ]);

   static dateKeyIsReal(text) {
      const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text);

      if (!match) {
         return false;
      }

      const year = Number(match[1]);
      const month = Number(match[2]);
      const day = Number(match[3]);
      const value = new Date(year, month - 1, day);

      return value.getFullYear() === year
         && value.getMonth() === month - 1
         && value.getDate() === day;
   }

   static checkDateKeys(relativePath, source) {
      return JsUnitTestStringLiterals.checkMatches(
         relativePath,
         source,
         this.DATE_KEY_RE,
         this.DATE_KEY_ORACLES,
         LintStrings.lint.messages.handwrittenDateKey,
         'VisitDateValidator.isoDateString',
         this.dateKeyIsReal);
   }
}
