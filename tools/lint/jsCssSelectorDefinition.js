import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsCssSelectorDefinition {
   static ROOT = process.cwd();

   static STYLE_FILES = [
      'styles/map-reflow.css',
      'styles/styles.css',
   ];


   static stripComments(source) {
      return source.replace(/\/\*[\s\S]*?\*\//g, match => match.replace(/[^\n]/g, ' '));
   }


   static stripKeyframes(source) {
      return source.replace(/@keyframes[^{]+\{(?:[^{}]|\{[^{}]*\})*\}/g, match => (
         match.replace(/[^\n]/g, ' ')
      ));
   }


   static selectorsIn(relativePath, source) {
      const text = this.stripKeyframes(this.stripComments(source));
      const selectors = [];
      let index = 0;

      while (index < text.length) {
         const brace = text.indexOf('{', index);

         if (brace < 0) {
            break;
         }

         const previousClose = text.lastIndexOf('}', brace);
         const start = previousClose < 0 ? 0 : previousClose + 1;
         const rawSelector = text.slice(start, brace).trim();
         const line = text.slice(0, brace).split('\n').length;

         if (!rawSelector.startsWith('@')) {
            rawSelector.split(',').forEach(part => {
               const selector = part.trim().replace(/\s+/g, ' ');

               if (selector) {
                  selectors.push({
                     path: relativePath,
                     line,
                     selector,
                  });
               }
            });
         }

         const close = text.indexOf('}', brace);
         index = close < 0 ? text.length : close + 1;
      }

      return selectors;
   }


   static readAll() {
      return this.STYLE_FILES.flatMap(relativePath => {
         const source = fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8');
         return this.selectorsIn(relativePath, source);
      });
   }
}
