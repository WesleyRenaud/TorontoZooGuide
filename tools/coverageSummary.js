import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { CommonStrings } from '../scripts/strings/commonStrings.js';
import { FormatString } from '../scripts/strings/formatString.js';

export class CoverageSummary {
   static SUMMARY_FILE = join(tmpdir(), 'tzg-coverage-summary.json');

   static MINIMUM_COVERAGE_PERCENT = 80;

   static API_COVERAGE_SCRIPT = 'coverage:py';

   static SCRIPTS_COVERAGE_SCRIPT = 'coverage:js';

   static COVERAGE_COMMANDS = [
      {
         label: 'API',
         script: CoverageSummary.API_COVERAGE_SCRIPT,
         parseCoverage: CoverageSummary.parseBackendCoverage,
      },
      {
         label: 'Scripts',
         script: CoverageSummary.SCRIPTS_COVERAGE_SCRIPT,
         parseCoverage: CoverageSummary.parseScriptsCoverage,
      },
   ];

   static runNpmScript(script) {
      return new Promise((resolve, reject) => {
         const child = spawn('npm', ['run', script], {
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
            resolve({ code, output });
         });
      });
   }

   static parseBackendCoverage(output) {
      const matches = [...output.matchAll(/^TOTAL\s+\d+\s+\d+\s+([\d.]+%)/gm)];
      const lastMatch = matches.at(-1);

      return CoverageSummary.parseCoveragePercent(lastMatch?.[1] ?? null);
   }

   static parseScriptsCoverage(output) {
      const matches = [...output.matchAll(/all files\s+\|\s+([\d.]+)\s+\|/g)];
      const lastMatch = matches.at(-1);

      return CoverageSummary.parseCoveragePercent(lastMatch ? `${ lastMatch[1] }%` : null);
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

   static printCoverageThresholdFailures(summary) {
      const failures = summary.filter(({ coverage }) => (
         !coverage || coverage.percent < CoverageSummary.MINIMUM_COVERAGE_PERCENT
      ));

      if (!failures.length) {
         return false;
      }

      console.error(FormatString.formatString(CommonStrings.common.coverageThresholdFailed, {
         percent: CoverageSummary.MINIMUM_COVERAGE_PERCENT,
      }));

      for (const { label, coverage } of failures) {
         console.error(FormatString.formatString(CommonStrings.common.coverageLine, {
            label,
            display: coverage?.display ?? CommonStrings.common.coverageUnavailable,
         }));
      }

      return true;
   }

   static writeCoverageSummary(summary) {
      writeFileSync(CoverageSummary.SUMMARY_FILE, JSON.stringify(summary), 'utf8');
   }

   static selectedCommands() {
      return CoverageSummary.COVERAGE_COMMANDS.filter(command => {
         if (process.argv.includes('--api')) {
            return command.script === CoverageSummary.API_COVERAGE_SCRIPT;
         }

         if (process.argv.includes('--scripts')) {
            return command.script === CoverageSummary.SCRIPTS_COVERAGE_SCRIPT;
         }

         return true;
      });
   }

   static async main() {
      if (process.argv.includes('--print-last-summary')) {
         const summary = JSON.parse(readFileSync(CoverageSummary.SUMMARY_FILE, 'utf8'));

         CoverageSummary.printCoverageSummary(summary);
         return 0;
      }

      const results = await Promise.all(
         CoverageSummary.selectedCommands().map(async command => {
            const result = await CoverageSummary.runNpmScript(command.script);

            return {
               label: command.label,
               coverage: command.parseCoverage(result.output),
               code: result.code,
               output: result.output,
            };
         })
      );

      for (const result of results) {
         if (result.output) {
            process.stdout.write(result.output);
         }
      }

      const summary = results.map(({ label, coverage }) => ({
         label,
         coverage,
      }));
      let exitCode = results.find(result => result.code !== 0)?.code ?? 0;

      CoverageSummary.writeCoverageSummary(summary);
      CoverageSummary.printCoverageSummary(summary);

      if (exitCode === 0 && CoverageSummary.printCoverageThresholdFailures(summary)) {
         exitCode = 1;
      }

      return exitCode;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         CoverageSummary.main().then(code => {
            process.exit(code);
         }).catch(error => {
            console.error(error);
            process.exit(1);
         });
      }
   }
}
