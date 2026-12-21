import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestFileStyle {
   static TEST_FILE_SUFFIX = '.test.mjs';

   static PRODUCTION_PREFIXES = [
      ['tests/scripts/tools/', 'tools'],
      ['tests/scripts/', 'scripts'],
   ];

   static FILES_WITHOUT_PRODUCTION_MODULE = new Set([
      'tests/scripts/pages/pageLandmarks.test.mjs',
   ]);

   static ROOT = process.cwd();

   static expectedProductionPath(relativePath) {
      const prefix = this.PRODUCTION_PREFIXES.find(([testPrefix]) => relativePath.startsWith(testPrefix));

      if (!prefix) {
         return null;
      }

      const [testPrefix, productionRoot] = prefix;
      const stem = relativePath.slice(testPrefix.length, -this.TEST_FILE_SUFFIX.length);

      return `${productionRoot}/${stem}.js`;
   }

   static checkFileName(relativePath) {
      if (this.FILES_WITHOUT_PRODUCTION_MODULE.has(relativePath)) {
         return [];
      }

      const productionPath = this.expectedProductionPath(relativePath);

      if (!productionPath) {
         return [FormatString.formatString(LintStrings.lint.messages.unknownTestDirectory, {
            path: relativePath,
         })];
      }

      if (fs.existsSync(path.join(this.ROOT, productionPath))) {
         return [];
      }

      return [FormatString.formatString(LintStrings.lint.messages.wrongProductionModule, {
         path: relativePath,
         productionPath,
      })];
   }
}
