import { JsRepeatedFixtureLiteralFixer } from './jsRepeatedFixtureLiteralFixer.js';
import { JsRepeatedFixtureLiteralStyle } from './jsRepeatedFixtureLiteralStyle.js';
import { JsUnitTestDateKeyStyle } from './jsUnitTestDateKeyStyle.js';
import { JsUnitTestDisplayClockStyle } from './jsUnitTestDisplayClockStyle.js';
import { JsUnitTestDisplayDateStyle } from './jsUnitTestDisplayDateStyle.js';
import { JsUnitTestFileStyle } from './jsUnitTestFileStyle.js';
import { JsUnitTestNameStyle } from './jsUnitTestNameStyle.js';
import { JsUnitTestSpacingStyle } from './jsUnitTestSpacingStyle.js';
import { JsUnitTestStructureStyle } from './jsUnitTestStructureStyle.js';
import { JsUnitTestTimeKeyStyle } from './jsUnitTestTimeKeyStyle.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestStyle {
   static ROOT = process.cwd();

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static walkTestFiles(dir, files = []) {
      if (!fs.existsSync(dir)) {
         return files;
      }

      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walkTestFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.test.mjs')) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static checkFile(fullPath) {
      const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));
      const source = fs.readFileSync(fullPath, 'utf8');
      const violations = JsUnitTestFileStyle.checkFileName(relativePath);

      violations.push(...JsUnitTestDisplayClockStyle.checkDisplayClocks(relativePath, source));
      violations.push(...JsUnitTestDisplayDateStyle.checkDisplayDates(relativePath, source));
      violations.push(...JsUnitTestDateKeyStyle.checkDateKeys(relativePath, source));
      violations.push(...JsUnitTestTimeKeyStyle.checkTimeKeys(relativePath, source));
      violations.push(...JsRepeatedFixtureLiteralStyle.checkRepeatedFixtureLiterals(relativePath, source));
      violations.push(...JsUnitTestNameStyle.checkTestNames(relativePath, source));
      violations.push(...JsUnitTestStructureStyle.checkStructure(relativePath, source));
      violations.push(...JsUnitTestSpacingStyle.checkTestSpacing(relativePath, source));

      return violations;
   }

   static main() {
      const testsDir = path.join(this.ROOT, 'tests/scripts');
      const testFiles = this.walkTestFiles(testsDir);
      const violations = [];

      if (process.argv.includes('--fix')) {
         testFiles.forEach(fullPath => {
            JsRepeatedFixtureLiteralFixer.fixRepeatedFixtureLiterals(fullPath);
         });
      }

      testFiles.forEach(fullPath => {
         violations.push(...this.checkFile(fullPath));
      });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnitTestViolations, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsUnitTestStyle.main());
      }
   }
}
