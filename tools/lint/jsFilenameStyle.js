import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsFilenameStyle {
   static rootDirs = [path.resolve('scripts'), path.resolve('tools/lint'), path.resolve('tools/accessibility')];

   static violations = [];

   static walk(dir) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walk(fullPath);
            return;
         }

         if (!entry.isFile() || !entry.name.endsWith('.js')) {
            return;
         }

         if (entry.name.includes('-')) {
            this.violations.push(path.relative(process.cwd(), fullPath));
         }
      });
   }

   static main() {
      this.violations = [];
      this.rootDirs.forEach(dir => this.walk(dir));

      if (this.violations.length > 0) {
         console.error(FormatString.formatString(LintStrings.lint.messages.jsFilenameHeader));
         this.violations.forEach(file => {
            console.error(file);
         });
         process.exit(1);
      }
      return 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsFilenameStyle.main());
      }
   }
}
