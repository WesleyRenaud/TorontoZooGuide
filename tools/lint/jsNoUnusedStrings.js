import { JsStringCatalogDefinition } from './jsStringCatalogDefinition.js';
import { JsStringCatalogUsage } from './jsStringCatalogUsage.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';


export class JsNoUnusedStrings {
   static collectViolations() {
      const leaves = JsStringCatalogDefinition.readAll();
      const files = JsStringCatalogUsage.usageFiles();
      const usageText = JsStringCatalogUsage.usageText(files);
      const keyCounts = JsStringCatalogUsage.keyCounts(leaves);

      return leaves
         .filter(leaf => !JsStringCatalogUsage.isUsed(leaf, files, usageText, keyCounts))
         .map(leaf => FormatString.formatString(LintStrings.lint.messages.unusedClass, {
            path: leaf.file,
            line: leaf.line,
            name: leaf.path,
         }));
   }


   static main() {
      const violations = this.collectViolations();

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedStrings, {
         count: violations.length,
      }));
      return 1;
   }


   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedStrings.main());
      }
   }
}
