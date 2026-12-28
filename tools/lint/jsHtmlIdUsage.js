import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsHtmlIdUsage {
   static ROOT = process.cwd();

   static PRODUCTION_DIRS = [
      'api',
      'pages',
      'scripts',
      'shared',
      'styles',
      'tools',
   ];

   static PRODUCTION_EXTENSIONS = ['.css', '.html', '.js', '.mjs', '.py', '.svg'];

   static TEMPLATE_PATTERN = /`([^`]*\$\{[^}]+\}[^`]*)`/g;

   static QUERY_CLASS_PATTERN = /(?:const|let|var)?\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*[^;\n]*querySelector\(\s*['"]\.([A-Za-z0-9_-]+)['"]\s*\)/g;

   static CONNECT_CONTROLS_PATTERN = /connectControls\(\s*[^,]+,\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)/g;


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


   static tokenCount(source, idName) {
      const pattern = new RegExp(`(?<![A-Za-z0-9_-])${idName}(?![A-Za-z0-9_-])`, 'g');
      return [...source.matchAll(pattern)].length;
   }


   static escapeRegExp(value) {
      return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
   }


   static constructedIdPatterns(productionText) {
      return [...productionText.matchAll(this.TEMPLATE_PATTERN)]
         .filter(match => match[1].replace(/\$\{[^}]+\}/g, '').length > 0)
         .map(match => {
            const pattern = this.escapeRegExp(match[1]).replace(/\\\$\\\{[^}]+\\\}/g, '.+');
            return new RegExp(`^${pattern}$`);
         });
   }


   static matchesConstructedId(idName, patterns) {
      return patterns.some(pattern => pattern.test(idName));
   }


   static disclosurePanelClasses(productionText) {
      const panelNames = new Set(
         [...productionText.matchAll(this.CONNECT_CONTROLS_PATTERN)].map(match => match[1])
      );
      const classes = new Set();

      [...productionText.matchAll(this.QUERY_CLASS_PATTERN)].forEach(match => {
         if (panelNames.has(match[1])) {
            classes.add(match[2]);
         }
      });

      return classes;
   }


   static isUsed(definition, productionText, definitionCount, constructedPatterns, panelClasses) {
      if (this.tokenCount(productionText, definition.name) > definitionCount) {
         return true;
      }

      if (this.matchesConstructedId(definition.name, constructedPatterns)) {
         return true;
      }

      return definition.classes.some(className => panelClasses.has(className));
   }
}
