import { JsSourceText } from './jsSourceText.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

export class JsClassDefinition {
   static ROOT = process.cwd();

   static IDENTIFIER = '[A-Za-z_$][\\w$]*';

   static CLASS_PATTERN = new RegExp(`^(?:export\\s+)?class\\s+(${this.IDENTIFIER})`, 'm');

   static SOURCE_DIRS = ['scripts', 'tools/lint', 'tools/accessibility'];

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static walkFiles(dir, extension, files = []) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            if (entry.name === 'node_modules') {
               return;
            }

            this.walkFiles(fullPath, extension, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith(extension)) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static readClass(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      const classMatch = source.match(this.CLASS_PATTERN);

      if (!classMatch) {
         return null;
      }

      return {
         relativePath: this.toPosix(path.relative(this.ROOT, fullPath)),
         className: classMatch[1],
         line: JsSourceText.lineNumberAtIndex(source, classMatch.index),
         source,
      };
   }

   static readAll() {
      return this.SOURCE_DIRS.flatMap(dir => (
         this.walkFiles(path.join(this.ROOT, dir), '.js')
            .map(file => this.readClass(file))
            .filter(Boolean)
      ));
   }
}
