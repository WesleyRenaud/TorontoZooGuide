import { JsImportStyleCheck } from './jsImportStyleCheck.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsImportStyle {
   static rootDirs = [path.resolve('scripts'), path.resolve('tools/lint'), path.resolve('tools/accessibility')];

   static shouldFix = process.argv.includes('--fix');

   static walk(dir, files = []) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walk(fullPath, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.js')) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static main() {
      const violations = this.rootDirs.flatMap(dir => (
         this.walk(dir).flatMap(fullPath => JsImportStyleCheck.checkFile(fullPath, this.shouldFix))
      ));

      if (violations.length > 0 && !this.shouldFix) {
         console.error(FormatString.formatString(LintStrings.lint.messages.jsImportHeader));
         violations.forEach(file => {
            console.error(file);
         });
         console.error(FormatString.formatString(LintStrings.lint.messages.jsImportFix));
         process.exit(1);
      }
      return 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsImportStyle.main());
      }
   }
}
