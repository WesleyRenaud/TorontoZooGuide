import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { cpus, tmpdir } from 'node:os';
import { join } from 'node:path';

const SUMMARY_FILE = join(tmpdir(), 'tzg-coverage-summary.json');
const MINIMUM_COVERAGE_PERCENT = 80;

const BUILD_COMMANDS = [
   {
      label: 'API',
      script: 'coverage:py',
      parseCoverage: parseBackendCoverage,
   },
   {
      label: 'Scripts',
      script: 'coverage:js',
      parseCoverage: parseScriptsCoverage,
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

function pytestWorkerCount() {
   return String(Math.max(2, cpus().length - 4));
}

function runNpmScript(script) {
   return new Promise((resolve, reject) => {
      const env = {
         ...process.env,
      };

      if (script === 'coverage:py' && !env.PYTEST_WORKERS) {
         env.PYTEST_WORKERS = pytestWorkerCount();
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

function parseBackendCoverage(output) {
   const matches = [...output.matchAll(/^TOTAL\s+\d+\s+\d+\s+([\d.]+%)/gm)];
   const lastMatch = matches.at(-1);

   return parseCoveragePercent(lastMatch?.[1] ?? null);
}

function parseScriptsCoverage(output) {
   const matches = [...output.matchAll(/all files\s+\|\s+([\d.]+)\s+\|/g)];
   const lastMatch = matches.at(-1);

   return parseCoveragePercent(lastMatch ? `${ lastMatch[1] }%` : null);
}

function parseCoveragePercent(value) {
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

function printCoverageSummary(summary) {
   console.log('\nCoverage summary:');

   for (const { label, coverage } of summary) {
      console.log(`${ label }: ${ coverage?.display ?? 'unavailable' }`);
   }
}

function coverageFailed(summary) {
   return summary.some(({ coverage }) => (
      !coverage || coverage.percent < MINIMUM_COVERAGE_PERCENT
   ));
}

const results = await Promise.all(
   BUILD_COMMANDS.map(async command => {
      const result = await runNpmScript(command.script);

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

writeFileSync(SUMMARY_FILE, JSON.stringify(summary), 'utf8');
printCoverageSummary(summary);

const failedCommand = results.find(result => result.code !== 0);

if (failedCommand) {
   process.exit(failedCommand.code);
}

if (coverageFailed(summary)) {
   console.error(`\nCoverage threshold failed. Minimum required: ${ MINIMUM_COVERAGE_PERCENT }%.`);
   process.exit(1);
}

console.log('Build complete!');
