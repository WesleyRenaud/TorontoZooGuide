import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { CommonStrings } from '../scripts/strings/commonStrings.js';
import { FormatString } from '../scripts/strings/formatString.js';

export class CleanBuildArtifacts {
   static ROOT_DIRECTORY = process.cwd();

   static GENERATED_DIRECTORY_NAMES = new Set([
      '__pycache__',
      '.pytest_cache',
      '.ruff_cache',
   ]);

   static removeDirectory(directoryPath) {
      fs.rmSync(directoryPath, {
         force: true,
         recursive: true,
      });
      console.log(FormatString.formatString(CommonStrings.common.removedDirectory, {
         path: path.relative(CleanBuildArtifacts.ROOT_DIRECTORY, directoryPath),
      }));
   }

   static cleanGeneratedDirectories(directoryPath) {
      const entries = fs.readdirSync(directoryPath, {
         withFileTypes: true,
      });

      entries.forEach(entry => {
         if (!entry.isDirectory()) {
            return;
         }

         const entryPath = path.join(directoryPath, entry.name);

         if (CleanBuildArtifacts.GENERATED_DIRECTORY_NAMES.has(entry.name)) {
            CleanBuildArtifacts.removeDirectory(entryPath);
            return;
         }

         CleanBuildArtifacts.cleanGeneratedDirectories(entryPath);
      });
   }

   static main() {
      CleanBuildArtifacts.cleanGeneratedDirectories(CleanBuildArtifacts.ROOT_DIRECTORY);
      return 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(CleanBuildArtifacts.main());
      }
   }
}
