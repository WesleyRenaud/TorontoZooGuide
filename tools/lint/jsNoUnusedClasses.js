import { JsClassDefinition } from './jsClassDefinition.js';
import { JsClassReferenceCollector } from './jsClassReferenceCollector.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsNoUnusedClasses {
   static main() {
      const classes = JsClassDefinition.readAll();
      const { referencedNames, referencedFiles } = JsClassReferenceCollector.collect(classes);

      const violations = classes
         .filter(definition => (
            !referencedNames.has(definition.className)
            && !referencedFiles.has(definition.relativePath)
         ))
         .map(definition => FormatString.formatString(LintStrings.lint.messages.unusedClass, {
            path: definition.relativePath,
            line: definition.line,
            name: definition.className,
         }));

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedClasses, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedClasses.main());
      }
   }
}
