import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { join } from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { pathToFileURL } from 'node:url';

export class RunJsCoverage {
   static ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');

   static EXCLUDES = JSON.parse(
      readFileSync(join(RunJsCoverage.ROOT, 'tools/coverage/jsCoverageExcludes.json'), 'utf8')
   ).exclude ?? [];

   static coverageArgs() {
      return [
         '--test',
         '--experimental-test-coverage',
         '--test-coverage-include=scripts/**/*.js',
         ...RunJsCoverage.EXCLUDES.flatMap(pattern => [`--test-coverage-exclude=${pattern}`]),
         'tests/scripts/**/*.test.mjs',
      ];
   }

   static main() {
      const child = spawn(process.execPath, RunJsCoverage.coverageArgs(), {
         cwd: RunJsCoverage.ROOT,
         stdio: 'inherit',
      });

      child.on('exit', (code, signal) => {
         if (signal) {
            process.kill(process.pid, signal);
            return;
         }

         process.exit(code ?? 1);
      });
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         RunJsCoverage.main();
      }
   }
}
