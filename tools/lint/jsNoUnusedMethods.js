import { JsMethodModule } from './jsMethodModule.js';
import { JsMethodUsage } from './jsMethodUsage.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsNoUnusedMethods {
   static main() {
      const modules = JsMethodModule.readAll();
      const index = JsMethodUsage.buildReferenceIndex(modules);
      const violations = [];

      modules
         .filter(module => module.className)
         .forEach(module => {
            module.methods.forEach(method => {
               if (!JsMethodUsage.isMethodUsed(method, module, modules, index)) {
                  violations.push(FormatString.formatString(LintStrings.lint.messages.unusedMethod, {
                     path: module.relativePath,
                     line: method.line,
                     owner: module.className,
                     name: method.name,
                  }));
               }
            });
         });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedJsMethods, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedMethods.main());
      }
   }
}
