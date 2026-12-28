import { JsHtmlIdDefinition } from './jsHtmlIdDefinition.js';
import { JsHtmlIdUsage } from './jsHtmlIdUsage.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';


export class JsNoUnusedIds {
   static collectViolations() {
      const definitions = JsHtmlIdDefinition.readAll();
      const productionText = JsHtmlIdUsage.productionText();
      const constructedPatterns = JsHtmlIdUsage.constructedIdPatterns(productionText);
      const panelClasses = JsHtmlIdUsage.disclosurePanelClasses(productionText);
      const definitionCounts = new Map();

      definitions.forEach(definition => {
         definitionCounts.set(
            definition.name,
            (definitionCounts.get(definition.name) ?? 0) + 1
         );
      });

      return definitions
         .filter(definition => !JsHtmlIdUsage.isUsed(
            definition,
            productionText,
            definitionCounts.get(definition.name),
            constructedPatterns,
            panelClasses
         ))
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
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedIds, {
         count: violations.length,
      }));
      return 1;
   }


   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedIds.main());
      }
   }
}
