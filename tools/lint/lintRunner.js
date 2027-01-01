import { spawn } from 'node:child_process';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class LintRunner {
   static MAP_COMMAND = ['node', 'tools/lint/mapSvgIntegrity.js'];

   static JS_COMMANDS = [
      ['node', 'tools/lint/jsFilenameStyle.js'],
      ['node', 'tools/lint/jsImportStyle.js'],
      ['node', 'tools/lint/jsOneClassPerFile.js'],
      ['node', 'tools/lint/jsClassOnlyFile.js'],
      ['node', 'tools/lint/jsNoUnusedMethods.js'],
      ['node', 'tools/lint/jsNoUnusedClasses.js'],
      ['node', 'tools/lint/jsNoUnusedCss.js'],
      ['node', 'tools/lint/jsNoUnusedStrings.js'],
      ['node', 'tools/lint/jsNoUnusedIds.js'],
      ['node', 'tools/lint/jsNoUnusedImages.js'],
      ['node', 'tools/lint/jsUnitTestStyle.js'],
      ['npx', 'eslint', '--cache', 'scripts', 'tests', 'tools'],
   ];

   static PY_COMMANDS = [
      ['python3', 'tools/checkSharedEnums.py'],
      ['python3', '-m', 'tools.lint.python_import_style'],
      ['python3', '-m', 'tools.lint.python_house_style'],
      ['python3', '-m', 'tools.lint.python_one_class_per_file'],
      ['python3', '-m', 'tools.lint.python_no_unused_methods'],
      ['python3', '-m', 'tools.lint.python_no_unused_classes'],
      ['python3', '-m', 'tools.lint.python_no_unused_constants'],
      ['python3', '-m', 'tools.lint.python_no_unused_enum_values'],
      ['python3', '-m', 'tools.lint.python_namespace_style'],
      ['python3', '-m', 'tools.lint.python_unit_test_style'],
      ['python3', '-m', 'tools.lint.json_seed_style'],
      ['ruff', 'check', '.'],
   ];

   static commands() {
      const onlyJs = process.argv.includes('--js');
      const onlyPy = process.argv.includes('--py');
      const commands = [];

      if (!onlyJs && !onlyPy) {
         commands.push(this.MAP_COMMAND);
      }

      if (!onlyPy) {
         commands.push(...this.JS_COMMANDS);
      }

      if (!onlyJs) {
         commands.push(...this.PY_COMMANDS);
      }

      return commands;
   }

   static runCommand(command) {
      return new Promise(resolve => {
         const child = spawn(command[0], command.slice(1), {
            cwd: process.cwd(),
            env: process.env,
         });
         let stdout = '';
         let stderr = '';
         let settled = false;

         const finish = code => {
            if (settled) {
               return;
            }

            settled = true;
            resolve({
               code,
               stdout,
               stderr,
            });
         };

         child.stdout.on('data', chunk => {
            stdout += chunk;
         });
         child.stderr.on('data', chunk => {
            stderr += chunk;
         });
         child.on('error', error => {
            stderr += `${error.message}\n`;
            finish(1);
         });
         child.on('close', code => {
            finish(code ?? 1);
         });
      });
   }

   static async main() {
      const results = await Promise.all(this.commands().map(command => this.runCommand(command)));
      let failed = false;

      results.forEach(result => {
         if (result.stdout) {
            process.stdout.write(result.stdout);
         }

         if (result.stderr) {
            process.stderr.write(result.stderr);
         }

         if (result.code !== 0) {
            failed = true;
         }
      });

      if (!failed && process.argv.includes('--js')) {
         console.log(LintStrings.lint.messages.allChecksPassed);
      }

      return failed ? 1 : 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         this.main().then(code => {
            process.exit(code);
         }).catch(error => {
            console.error(error);
            process.exit(1);
         });
      }
   }
}
