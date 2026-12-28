import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsImageUsage {
   static ROOT = process.cwd();

   static PRODUCTION_DIRS = [
      'api',
      'images',
      'pages',
      'scripts',
      'shared',
      'styles',
      'tools',
   ];

   static PRODUCTION_EXTENSIONS = ['.css', '.html', '.js', '.json', '.mjs', '.py', '.svg'];

   static DETAIL_DIR = 'images/details';

   static TEMPLATE_PATTERN = /`([^`]*images\/[^`]*)`/g;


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


   static escapeRegExp(value) {
      return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
   }


   static constructedPath(template) {
      const imagesIndex = template.indexOf('images/');

      if (imagesIndex < 0 || !template.includes('${')) {
         return null;
      }

      return template.slice(imagesIndex);
   }


   static constructedPatterns(productionText) {
      return [...productionText.matchAll(this.TEMPLATE_PATTERN)]
         .map(match => this.constructedPath(match[1]))
         .filter(Boolean)
         .map(template => {
            const pattern = this.escapeRegExp(template).replace(
               /\\\$\\\{[^}]+\\\}/g,
               '[^/]+'
            );
            return new RegExp(`^${pattern}$`);
         });
   }


   static quotedName(productionText, name) {
      return productionText.includes(`'${name}'`) || productionText.includes(`"${name}"`);
   }


   static detailDirectories(productionText) {
      const detailRoot = path.join(this.ROOT, this.DETAIL_DIR);

      if (!fs.existsSync(detailRoot)) {
         return new Set();
      }

      return new Set(
         fs.readdirSync(detailRoot, { withFileTypes: true })
            .filter(entry => entry.isDirectory() && this.quotedName(productionText, entry.name))
            .map(entry => entry.name)
      );
   }


   static isUsed(definition, productionText, constructedPatterns, detailDirectories) {
      if (productionText.includes(definition.path)) {
         return true;
      }

      if (constructedPatterns.some(pattern => pattern.test(definition.path))) {
         return true;
      }

      const parts = definition.path.split('/');

      return parts[0] === 'images'
         && parts[1] === 'details'
         && parts.length >= 4
         && detailDirectories.has(parts[2]);
   }
}
