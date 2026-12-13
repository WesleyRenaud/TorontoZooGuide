import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';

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
         return `${relativePath}: expected exactly one class named ${expected}, found none`;
      }

      if (classes.length > 1) {
         return `${relativePath}: expected exactly one class, found ${classes.length}: ${classes.join(', ')}`;
      }

      if (classes[0] !== expected) {
         return `${relativePath}: class ${classes[0]} must match file name ${expected}`;
      }

      return null;
   }

   static main() {
      const violations = [];

      ['scripts', 'tools/lint'].forEach(dir => {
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
      console.error(`\nFound ${violations.length} one-class-per-file violation(s).`);
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsOneClassPerFile.main());
      }
   }
}
