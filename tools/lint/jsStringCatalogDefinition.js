import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { Strings } from '../../scripts/strings.js';


export class JsStringCatalogDefinition {
   static ROOT = process.cwd();

   static SOURCE_FILES = [
      'scripts/strings/checkStrings.js',
      'scripts/strings/commonStrings.js',
      'scripts/strings/consoleStrings.js',
      'scripts/strings/guestStatusStrings.js',
      'scripts/strings/itineraryStrings.js',
      'scripts/strings/lintStrings.js',
      'scripts/strings/mapStrings.js',
      'scripts/strings/pageStrings.js',
   ];


   static collectLeaves(value, parts, leaves) {
      if (typeof value === 'string' || typeof value === 'function') {
         leaves.push({
            path: parts.join('.'),
            key: parts[parts.length - 1],
            parent: parts.slice(0, -1).join('.'),
         });
         return;
      }

      if (Array.isArray(value) || !value || typeof value !== 'object') {
         return;
      }

      Object.entries(value).forEach(([key, item]) => {
         this.collectLeaves(item, parts.concat(key), leaves);
      });
   }


   static catalogBags() {
      const bags = {};

      Object.getOwnPropertyNames(Strings).forEach(key => {
         const value = Strings[key];

         if (value && typeof value === 'object') {
            bags[key] = value;
         }
      });

      return bags;
   }


   static locationsByPath() {
      const locations = new Map();

      this.SOURCE_FILES.forEach(relativePath => {
         const source = fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8');
         const stack = [];

         source.split('\n').forEach((line, index) => {
            const staticMatch = line.match(/^(\s*)static\s+([A-Za-z_][A-Za-z0-9_]*)\s*=/);
            const match = staticMatch ?? line.match(/^(\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:/);

            if (!match) {
               return;
            }

            const indent = match[1].length;
            const key = match[2];

            while (stack.length > 0 && stack[stack.length - 1].indent >= indent) {
               stack.pop();
            }

            stack.push({ key, indent });
            locations.set(stack.map(entry => entry.key).join('.'), {
               path: relativePath,
               line: index + 1,
            });
         });
      });

      return locations;
   }


   static readAll() {
      const leaves = [];
      const locations = this.locationsByPath();

      this.collectLeaves(this.catalogBags(), [], leaves);

      return leaves.map(leaf => {
         const location = locations.get(leaf.path) ?? {
            path: 'scripts/strings.js',
            line: 1,
         };

         return {
            ...leaf,
            file: location.path,
            line: location.line,
         };
      });
   }
}
