import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsOneClassPerFile {
   static ROOT = process.cwd();

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static camelToPascal(stem) {
      return stem.charAt(0).toUpperCase() + stem.slice(1);
   }

   static walkJsFiles(dir, files = []) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walkJsFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.js')) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static topLevelClassNames(source) {
      const names = [];
      const classPattern = /^(?:export\s+(?:default\s+)?)?class\s+([A-Za-z_$][\w$]*)/gm;
      let match = classPattern.exec(source);

      while (match) {
         names.push(match[1]);
         match = classPattern.exec(source);
      }

      return names;
   }

   static checkFile(fullPath) {
      const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));
      const expected = this.camelToPascal(path.parse(fullPath).name);
      const source = fs.readFileSync(fullPath, 'utf8');
      const classes = this.topLevelClassNames(source);

      if (classes.length === 0) {
         return FormatString.formatString(LintStrings.lint.messages.oneClassNone, {
            path: relativePath,
            expected,
         });
      }

      if (classes.length > 1) {
         return FormatString.formatString(LintStrings.lint.messages.oneClassMany, {
            path: relativePath,
            count: classes.length,
            names: classes.join(', '),
         });
      }

      if (classes[0] !== expected) {
         return FormatString.formatString(LintStrings.lint.messages.classNameMismatch, {
            path: relativePath,
            name: classes[0],
            expected,
         });
      }

      return null;
   }

   static main() {
      const violations = [];

      ['scripts', 'tools/lint', 'tools/accessibility'].forEach(dir => {
         this.walkJsFiles(path.join(this.ROOT, dir)).forEach(fullPath => {
         const violation = this.checkFile(fullPath);

         if (violation) {
            violations.push(violation);
         }
         });
      });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundOneClassViolations, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsOneClassPerFile.main());
      }
   }
}
