import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsCssStyleUsage {
   static ROOT = process.cwd();

   static PRODUCTION_DIRS = [
      'api',
      'images',
      'pages',
      'scripts',
      'shared',
      'tools',
   ];

   static PRODUCTION_EXTENSIONS = ['.html', '.js', '.mjs', '.py', '.svg'];

   static STYLE_FILES = [
      'styles/map-reflow.css',
      'styles/styles.css',
      'styles/tokens.css',
   ];

   static VENDOR_CLASSES = [
      'animate',
      'cur-month',
      'cur-year',
      'nextMonthDay',
      'numInputWrapper',
      'prevMonthDay',
      'selected',
      'today',
   ];

   static DYNAMIC_CLASS_PREFIXES = [
      'explore-update-type-',
      'flatpickr-',
      'itinerary-day-action-feedback--',
      'itinerary-day-scheduled-pill--region-',
   ];


   static walkFiles(dir, files = []) {
      if (!fs.existsSync(dir)) {
         return files;
      }

      fs.readdirSync(dir, { withFileTypes: true }).forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            if (entry.name === 'node_modules' || entry.name === 'tests') {
               return;
            }

            this.walkFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && this.PRODUCTION_EXTENSIONS.includes(path.extname(entry.name))) {
            files.push(fullPath);
         }
      });

      return files;
   }


   static productionText() {
      return this.PRODUCTION_DIRS
         .flatMap(dir => this.walkFiles(path.join(this.ROOT, dir)))
         .map(fullPath => fs.readFileSync(fullPath, 'utf8'))
         .join('\n');
   }


   static styleText() {
      return this.STYLE_FILES
         .map(relativePath => fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8'))
         .join('\n');
   }


   static hasClassName(source, className) {
      const pattern = new RegExp(`(?<![A-Za-z0-9_-])${className}(?![A-Za-z0-9_-])`);
      return pattern.test(source);
   }


   static isAllowedClass(className, productionText) {
      if (this.VENDOR_CLASSES.includes(className)) {
         return true;
      }

      return this.DYNAMIC_CLASS_PREFIXES.some(prefix => (
         className.startsWith(prefix) && productionText.includes(prefix)
      ));
   }


   static isClassUsed(className, productionText) {
      return this.isAllowedClass(className, productionText)
         || this.hasClassName(productionText, className);
   }


   static isTokenUsed(tokenName, productionText, styleText) {
      const bareName = tokenName.slice(2);

      return styleText.includes(`var(${tokenName}`)
         || productionText.includes(tokenName)
         || productionText.includes(bareName);
   }
}
