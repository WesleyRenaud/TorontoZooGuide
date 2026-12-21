import { JsUnitTestStringLiterals } from './jsUnitTestStringLiterals.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestDisplayDateStyle {
   static DISPLAY_DATE_RE = /(?<![A-Za-z])(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}/g;

   static DISPLAY_DATE_ORACLES = new Set([
      'tests/scripts/visitDates/visitDateFormatter.test.mjs',
   ]);

   static checkDisplayDates(relativePath, source) {
      return JsUnitTestStringLiterals.checkMatches(
         relativePath,
         source,
         this.DISPLAY_DATE_RE,
         this.DISPLAY_DATE_ORACLES,
         LintStrings.lint.messages.handwrittenDisplayDate,
         'VisitDateFormatter.displayMonthDayYear',);
   }
}
