import { JsUnitTestStringLiterals } from './jsUnitTestStringLiterals.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestDisplayClockStyle {
   static DISPLAY_CLOCK_RE = /(?<!\d)(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)? [AP]M\b/g;

   static DISPLAY_CLOCK_ORACLES = new Set([
      'tests/scripts/shared/zooClockTimeHelper.test.mjs',
   ]);

   static checkDisplayClocks(relativePath, source) {
      return JsUnitTestStringLiterals.checkMatches(
         relativePath,
         source,
         this.DISPLAY_CLOCK_RE,
         this.DISPLAY_CLOCK_ORACLES,
         LintStrings.lint.messages.handwrittenDisplayClock,
         'ZooClockTimeHelper.displayString',);
   }
}
