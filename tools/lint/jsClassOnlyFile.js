import { JsClassOnlyFileCheck } from './jsClassOnlyFileCheck.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsClassOnlyFile {
   static ROOT = process.cwd();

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

   static main() {
      const violations = [];

      ['scripts', 'tools/lint', 'tools/accessibility'].forEach(dir => {
         this.walkJsFiles(path.join(this.ROOT, dir)).forEach(fullPath => {
            violations.push(...JsClassOnlyFileCheck.checkFile(fullPath));
         });
      });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundClassOnlyViolations, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsClassOnlyFile.main());
      }
   }
}
