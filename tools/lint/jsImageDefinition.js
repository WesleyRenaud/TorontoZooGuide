import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';


export class JsImageDefinition {
   static ROOT = process.cwd();

   static IMAGE_DIR = 'images';

   static IMAGE_EXTENSIONS = ['.gif', '.ico', '.jpeg', '.jpg', '.png', '.svg', '.webp'];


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
            this.walkFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && this.IMAGE_EXTENSIONS.includes(path.extname(entry.name).toLowerCase())) {
            files.push(fullPath);
         }
      });

      return files;
   }


   static readAll() {
      return this.walkFiles(path.join(this.ROOT, this.IMAGE_DIR))
         .map(fullPath => {
            const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));

            return {
               path: relativePath,
               line: 1,
               name: relativePath,
            };
         })
         .sort((left, right) => left.path.localeCompare(right.path));
   }
}
