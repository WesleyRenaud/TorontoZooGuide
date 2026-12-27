import { JsCssSelectorDefinition } from './jsCssSelectorDefinition.js';
import { JsCssSelectorUsage } from './jsCssSelectorUsage.js';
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


   static unusedSelectorMessage(definition) {
      return FormatString.formatString(LintStrings.lint.messages.unusedClass, {
         path: definition.path,
         line: definition.line,
         name: definition.selector,
      });
   }


   static collectViolations() {
      const definitions = JsCssStyleDefinition.readAll();
      const productionText = JsCssStyleUsage.productionText();
      const styleText = JsCssStyleUsage.styleText();
      const unusedDefinitions = definitions.filter(definition => {
         if (definition.kind === 'token') {
            return !JsCssStyleUsage.isTokenUsed(definition.name, productionText, styleText);
         }

         return !JsCssStyleUsage.isClassUsed(definition.name, productionText);
      });
      const unusedClassNames = new Set(
         unusedDefinitions
            .filter(definition => definition.kind === 'class')
            .map(definition => definition.name)
      );
      const usage = JsCssSelectorUsage.readUsage();
      const unusedSelectors = JsCssSelectorDefinition.readAll().filter(definition => {
         const compounds = JsCssSelectorUsage.parseSelector(definition.selector);
         const classNames = compounds.flatMap(compound => compound.classes);

         if (classNames.some(className => unusedClassNames.has(className))) {
            return false;
         }

         return !JsCssSelectorUsage.selectorUsed(definition.selector, usage);
      });

      return [
         ...unusedDefinitions.map(definition => this.unusedMessage(definition)),
         ...unusedSelectors.map(definition => this.unusedSelectorMessage(definition)),
      ];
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
