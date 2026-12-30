import { JsSharedEnumUsage } from './jsSharedEnumUsage.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsStringCatalogUsage {
   static ROOT = process.cwd();

   static PRODUCTION_DIRS = [
      'api',
      'pages',
      'scripts',
      'shared',
      'tools',
   ];

   static PRODUCTION_EXTENSIONS = ['.html', '.js', '.mjs', '.py', '.json', '.svg'];

   static CATALOG_FILES = [
      'scripts/strings.js',
      'scripts/strings/checkStrings.js',
      'scripts/strings/commonStrings.js',
      'scripts/strings/consoleStrings.js',
      'scripts/strings/guestStatusStrings.js',
      'scripts/strings/itineraryStrings.js',
      'scripts/strings/lintStrings.js',
      'scripts/strings/mapStrings.js',
      'scripts/strings/pageStrings.js',
      'tools/exportStringValues.mjs',
   ];


   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }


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


   static usageFiles() {
      const productionFiles = this.PRODUCTION_DIRS
         .flatMap(dir => this.walkFiles(path.join(this.ROOT, dir)))
         .map(fullPath => this.toPosix(path.relative(this.ROOT, fullPath)))
         .filter(relativePath => (
            !this.CATALOG_FILES.includes(relativePath)
            && !relativePath.startsWith('shared/enums/')
         ))
      const testConfigurationFiles = fs.globSync(['tests/conftest.py', 'tests/**/conftest.py'], {
         cwd: this.ROOT,
      }).map(file => this.toPosix(file));

      return [...productionFiles, ...testConfigurationFiles]
         .map(relativePath => ({
            path: relativePath,
            text: fs.readFileSync(path.join(this.ROOT, relativePath), 'utf8'),
         }));
   }


   static usageText(files) {
      return files.map(file => file.text).join('\n');
   }


   static keyCounts(leaves) {
      const counts = new Map();

      leaves.forEach(leaf => {
         counts.set(leaf.key, (counts.get(leaf.key) ?? 0) + 1);
      });

      return counts;
   }


   static hasPropertyAccess(text, key) {
      return new RegExp(`\\.${key}\\b|\\[['"]${key}['"]\\]|\\[ ['"]${key}['"] \\]`).test(text);
   }


   static hasQualifiedAccess(text, leaf) {
      const parentLast = leaf.parent.split('.').at(-1) ?? '';
      const escapedPath = leaf.path.replaceAll('.', '\\.');

      return new RegExp(
         `(?:Strings|LintStrings|strings|dayPlannerStrings|removedItemsStrings)\\.${leaf.key}\\b`
         + `|${parentLast}\\.${leaf.key}\\b`
         + `|${escapedPath}`
      ).test(text);
   }


   static hasFstringPrefix(pathName, usageText) {
      const parts = pathName.split('.');

      for (let index = 1; index < parts.length; index += 1) {
         if (usageText.includes(`${parts.slice(0, index).join('.')}.{`)) {
            return true;
         }
      }

      return false;
   }


   static isUsed(leaf, files, usageText, keyCounts) {
      if (JsSharedEnumUsage.usedValues().has(leaf.key)) {
         return true;
      }

      if (usageText.includes(leaf.path) || this.hasFstringPrefix(leaf.path, usageText)) {
         return true;
      }

      const unique = keyCounts.get(leaf.key) === 1;

      if (unique && (
         this.hasPropertyAccess(usageText, leaf.key)
         || usageText.includes(`'${leaf.key}'`)
         || usageText.includes(`"${leaf.key}"`)
      )) {
         return true;
      }

      if (leaf.parent) {
         const parentLast = leaf.parent.split('.').at(-1);

         if (usageText.includes(`${leaf.parent}[`) || usageText.includes(`${parentLast}[`)) {
            return true;
         }
      }

      if (!unique && leaf.parent && usageText.includes(leaf.parent)) {
         const parentLast = leaf.parent.split('.').at(-1);

         if (files.some(file => (
            file.text.includes(parentLast)
            && (
               this.hasQualifiedAccess(file.text, leaf)
               || new RegExp(`strings\\.${leaf.key}\\b`).test(file.text)
            )
         ))) {
            return true;
         }
      }

      return leaf.path.startsWith('reports.')
         && leaf.key === 'kind'
         && usageText.includes('reports()')
         && usageText.includes("'kind'");
   }
}
