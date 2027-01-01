import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { cpus } from 'node:os';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { CommonStrings } from '../scripts/strings/commonStrings.js';
import { FormatString } from '../scripts/strings/formatString.js';

export class RunBuild {
   static SUMMARY_FILE = join(tmpdir(), 'tzg-coverage-summary.json');

   static MINIMUM_COVERAGE_PERCENT = 80;

   static API_COVERAGE_SCRIPT = 'coverage:py';

   static BUILD_COMMANDS = [
      {
         label: 'API',
         script: RunBuild.API_COVERAGE_SCRIPT,
         parseCoverage: RunBuild.parseBackendCoverage,
      },
      {
         label: 'Scripts',
         script: 'coverage:js',
         parseCoverage: RunBuild.parseScriptsCoverage,
      },
      {
         label: 'lint',
         script: 'lint',
      },
      {
         label: 'a11y',
         script: 'test:a11y',
      },
   ];

   static pytestWorkerCount() {
      return String(Math.max(2, cpus().length - 4));
   }

   static runNpmScript(script) {
      return new Promise((resolve, reject) => {
         const env = {
            ...process.env,
         };

         if (script === RunBuild.API_COVERAGE_SCRIPT && !env.PYTEST_WORKERS) {
            env.PYTEST_WORKERS = RunBuild.pytestWorkerCount();
         }

         const child = spawn('npm', ['run', script], {
            env,
            stdio: ['inherit', 'pipe', 'pipe'],
         });
         let output = '';

         child.stdout.on('data', chunk => {
            output += chunk.toString();
         });

         child.stderr.on('data', chunk => {
            output += chunk.toString();
         });

         child.on('error', reject);
         child.on('close', code => {
            resolve({
               code: code ?? 1,
               output,
            });
         });
      });
   }

   static parseBackendCoverage(output) {
      const matches = [...output.matchAll(/^TOTAL\s+\d+\s+\d+\s+([\d.]+%)/gm)];
      const lastMatch = matches.at(-1);

      return RunBuild.parseCoveragePercent(lastMatch?.[1] ?? null);
   }

   static parseScriptsCoverage(output) {
      const matches = [...output.matchAll(/all files\s+\|\s+([\d.]+)\s+\|/g)];
      const lastMatch = matches.at(-1);

      return RunBuild.parseCoveragePercent(lastMatch ? `${ lastMatch[1] }%` : null);
   }

   static parseCoveragePercent(value) {
      if (!value) {
         return null;
      }

      const percent = Number.parseFloat(value);

      if (!Number.isFinite(percent)) {
         return null;
      }

      return {
         display: value,
         percent,
      };
   }

   static printCoverageSummary(summary) {
      console.log(CommonStrings.common.coverageSummary);

      for (const { label, coverage } of summary) {
         console.log(FormatString.formatString(CommonStrings.common.coverageLine, {
            label,
            display: coverage?.display ?? CommonStrings.common.coverageUnavailable,
         }));
      }
   }

   static coverageFailed(summary) {
      return summary.some(({ coverage }) => (
         !coverage || coverage.percent < RunBuild.MINIMUM_COVERAGE_PERCENT
      ));
   }

   static async main() {
      const results = await Promise.all(
         RunBuild.BUILD_COMMANDS.map(async command => {
            const result = await RunBuild.runNpmScript(command.script);

            return {
               ...command,
               ...result,
            };
         })
      );

      for (const result of results) {
         if (result.output) {
            process.stdout.write(result.output);
         }
      }

      const summary = results
         .filter(result => result.parseCoverage)
         .map(result => ({
            label: result.label,
            coverage: result.parseCoverage(result.output),
         }));

      writeFileSync(RunBuild.SUMMARY_FILE, JSON.stringify(summary), 'utf8');
      RunBuild.printCoverageSummary(summary);

      const failedCommand = results.find(result => result.code !== 0);

      if (failedCommand) {
         return failedCommand.code;
      }

      if (RunBuild.coverageFailed(summary)) {
         console.error(FormatString.formatString(CommonStrings.common.coverageThresholdFailed, {
            percent: RunBuild.MINIMUM_COVERAGE_PERCENT,
         }));
         return 1;
      }

      console.log(CommonStrings.common.buildComplete);
      return 0;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         RunBuild.main().then(code => {
            process.exit(code);
         }).catch(error => {
            console.error(error);
            process.exit(1);
         });
      }
   }
}
