import { JsCssStyleDefinition } from './jsCssStyleDefinition.js';
import { JsCssStyleUsage } from './jsCssStyleUsage.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';


export class JsNoUnusedCss {
   static unusedMessage(definition) {
      const name = definition.kind === 'class'
         ? `.${definition.name}`
         : definition.name;

      return FormatString.formatString(LintStrings.lint.messages.unusedClass, {
         path: definition.path,
         line: definition.line,
         name,
      });
   }


   static collectViolations() {
      const definitions = JsCssStyleDefinition.readAll();
      const productionText = JsCssStyleUsage.productionText();
      const styleText = JsCssStyleUsage.styleText();

      return definitions
         .filter(definition => {
            if (definition.kind === 'token') {
               return !JsCssStyleUsage.isTokenUsed(definition.name, productionText, styleText);
            }

            return !JsCssStyleUsage.isClassUsed(definition.name, productionText);
         })
         .map(definition => this.unusedMessage(definition));
   }


   static main() {
      const violations = this.collectViolations();

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedCss, {
         count: violations.length,
      }));
      return 1;
   }


   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedCss.main());
      }
   }
}
