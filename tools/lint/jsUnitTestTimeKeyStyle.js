import { JsUnitTestStringLiterals } from './jsUnitTestStringLiterals.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestTimeKeyStyle {
   static TIME_KEY_RE = /(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d]| ?[AaPp][Mm])/g;

   static TIME_KEY_ORACLES = new Set([
      'tests/scripts/shared/zooClockTimeHelper.test.mjs',
   ]);

   static checkTimeKeys(relativePath, source) {
      return JsUnitTestStringLiterals.checkMatches(
         relativePath,
         source,
         this.TIME_KEY_RE,
         this.TIME_KEY_ORACLES,
         LintStrings.lint.messages.handwrittenTimeKey,
         'ZooClockTimeHelper.timeKeyString',);
   }
}
