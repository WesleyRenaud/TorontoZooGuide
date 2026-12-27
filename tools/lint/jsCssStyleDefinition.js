import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsCssStyleDefinition {
   static ROOT = process.cwd();

   static STYLE_FILES = [
      'styles/map-reflow.css',
      'styles/styles.css',
      'styles/tokens.css',
   ];

   static CLASS_PATTERN = /\.([A-Za-z_][A-Za-z0-9_-]*)/g;

   static TOKEN_PATTERN = /(--[A-Za-z0-9_-]+)\s*:/g;


   static stripComments(source) {
      return source.replace(/\/\*[\s\S]*?\*\//g, match => match.replace(/[^\n]/g, ' '));
   }


   static definitionsIn(relativePath, source) {
      const stripped = this.stripComments(source);
      const definitions = [];

      stripped.split('\n').forEach((line, index) => {
         [...line.matchAll(this.CLASS_PATTERN)].forEach(match => {
            definitions.push({
               kind: 'class',
               name: match[1],
               path: relativePath,
               line: index + 1,
            });
         });
         [...line.matchAll(this.TOKEN_PATTERN)].forEach(match => {
            definitions.push({
               kind: 'token',
               name: match[1],
               path: relativePath,
               line: index + 1,
            });
         });
      });

      return definitions;
   }


   static readAll() {
      const definitions = [];
      const seen = new Set();

      this.STYLE_FILES.forEach(relativePath => {
         const source = fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8');

         this.definitionsIn(relativePath, source).forEach(definition => {
            const key = `${definition.kind}:${definition.name}`;

            if (seen.has(key)) {
               return;
            }

            seen.add(key);
            definitions.push(definition);
         });
      });

      return definitions;
   }
}
