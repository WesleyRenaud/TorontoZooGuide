import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsHtmlIdDefinition {
   static ROOT = process.cwd();

   static PAGE_DIR = 'pages';

   static ID_PATTERN = /\bid="([^"]+)"/g;

   static TAG_PATTERN = /<([A-Za-z][\w:-]*)([^>]*\bid="([^"]+)"[^>]*)>/g;

   static CLASS_PATTERN = /\bclass="([^"]+)"/;


   static pageFiles() {
      const pageDir = path.join(this.ROOT, this.PAGE_DIR);

      if (!fs.existsSync(pageDir)) {
         return [];
      }

      return fs.readdirSync(pageDir)
         .filter(name => name.endsWith('.html'))
         .map(name => `${this.PAGE_DIR}/${name}`);
   }


   static classesIn(attributes) {
      const match = attributes.match(this.CLASS_PATTERN);

      if (!match) {
         return [];
      }

      return match[1].split(/\s+/).filter(Boolean);
   }


   static classesById(source) {
      const classesById = new Map();

      [...source.matchAll(this.TAG_PATTERN)].forEach(match => {
         classesById.set(match[3], this.classesIn(match[2]));
      });

      return classesById;
   }


   static definitionsIn(relativePath, source) {
      const classesById = this.classesById(source);
      const definitions = [];

      source.split('\n').forEach((line, index) => {
         [...line.matchAll(this.ID_PATTERN)].forEach(match => {
            definitions.push({
               name: match[1],
               path: relativePath,
               line: index + 1,
               classes: classesById.get(match[1]) ?? [],
            });
         });
      });

      return definitions;
   }


   static readAll() {
      return this.pageFiles().flatMap(relativePath => {
         const source = fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8');
         return this.definitionsIn(relativePath, source);
      });
   }
}
