import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsSharedEnumUsage {
   static ROOT = process.cwd();
   static cachedUsedValues = null;


   static readJson(relativePath) {
      return JSON.parse(fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8'));
   }


   static wireValue(value) {
      if (value && typeof value === 'object') {
         return String(value.kind);
      }

      return String(value);
   }


   static usageText() {
      const files = [];
      const roots = ['api', 'pages', 'scripts', 'shared', 'tools'];

      const walk = dir => {
         if (!fs.existsSync(dir)) {
            return;
         }

         fs.readdirSync(dir, { withFileTypes: true }).forEach(entry => {
            const fullPath = path.join(dir, entry.name);

            if (entry.isDirectory()) {
               if (entry.name === 'node_modules' || entry.name === 'tests') {
                  return;
               }

               walk(fullPath);
               return;
            }

            if (!entry.isFile()) {
               return;
            }

            const relativePath = fullPath.split(path.sep).join('/');
            const extension = path.extname(entry.name);

            if (!['.html', '.js', '.mjs', '.py', '.json', '.svg'].includes(extension)) {
               return;
            }

            if (
               relativePath.startsWith('shared/enums/')
               || relativePath.startsWith('scripts/strings/')
               || relativePath === 'scripts/strings.js'
            ) {
               return;
            }

            files.push(fs.readFileSync(fullPath, 'utf8'));
         });
      };

      roots.forEach(root => walk(path.join(this.ROOT, root)));
      return files.join('\n');
   }


   static classIsWalked(classNames, text) {
      return classNames.some(className => (
         new RegExp(`\\bfor\\s+\\w+\\s+in\\s+${className}\\b`).test(text)
         || new RegExp(`\\b${className}\\s*\\(`).test(text)
         || text.includes(`${className}.VALUES`)
         || text.includes(`${className}.__members__`)
      ));
   }


   static memberIsUsed(name, value, classNames, text) {
      if (this.classIsWalked(classNames, text)) {
         return true;
      }

      if (new RegExp(`\\b${name}\\b`).test(text)) {
         return true;
      }

      return value !== '' && new RegExp(`(^|[^A-Za-z0-9_])${value}([^A-Za-z0-9_]|$)`).test(text);
   }


   static usedValues() {
      if (this.cachedUsedValues) {
         return this.cachedUsedValues;
      }

      const text = this.usageText();
      const catalog = this.readJson('shared/enums/catalog.json');
      const usedValues = new Set();

      catalog.enums.forEach(entry => {
         const members = this.readJson(`shared/enums/${entry.json}`);
         const classNames = [entry.pythonClass];

         if (entry.javascriptClass) {
            classNames.push(entry.javascriptClass);
         }

         Object.entries(members).forEach(([name, value]) => {
            const wireValue = this.wireValue(value);

            if (this.memberIsUsed(name, wireValue, classNames, text)) {
               usedValues.add(wireValue);
            }
         });
      });

      this.cachedUsedValues = usedValues;
      return usedValues;
   }
}
