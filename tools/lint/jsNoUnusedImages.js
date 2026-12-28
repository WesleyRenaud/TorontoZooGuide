import { JsImageDefinition } from './jsImageDefinition.js';
import { JsImageUsage } from './jsImageUsage.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';


export class JsNoUnusedImages {
   static collectViolations() {
      const definitions = JsImageDefinition.readAll();
      const usedPaths = JsImageUsage.usedPaths(JsImageUsage.productionText());

      return definitions
         .filter(definition => !JsImageUsage.isUsed(definition, usedPaths))
         .map(definition => FormatString.formatString(LintStrings.lint.messages.unusedClass, {
            path: definition.path,
            line: definition.line,
            name: definition.name,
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
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedImages, {
         count: violations.length,
      }));
      return 1;
   }


   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedImages.main());
      }
   }
}
