import { AccessibilityServer } from './accessibilityServer.js';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';
import { AnimalsSuite } from './suites/animalsSuite.js';
import { ConsoleOperationsSuite } from './suites/consoleOperationsSuite.js';
import { ItinerarySuite } from './suites/itinerarySuite.js';
import { MapSuite } from './suites/mapSuite.js';

export class AccessibilityRunner {
   static SUITES = Object.freeze([
      MapSuite,
      AnimalsSuite,
      ItinerarySuite,
      ConsoleOperationsSuite,
   ]);

   static async runSuite(Suite, browser, baseUrl) {
      const suiteStart = Date.now();
      const result = await Suite.run(browser, baseUrl);
      const elapsed = ((Date.now() - suiteStart) / 1000).toFixed(2);

      return {
         result,
         elapsed,
      };
   }

   static async main() {
      const startTime = Date.now();
      const server = new AccessibilityServer();
      let browser = null;

      try {
         const baseUrl = await server.start();

         browser = await chromium.launch({ headless: true });

         const runs = await Promise.all(
            AccessibilityRunner.SUITES.map(Suite => AccessibilityRunner.runSuite(Suite, browser, baseUrl))
         );
         let totalChecks = 0;
         let totalFailures = 0;

         for (const { result, elapsed } of runs) {
            totalChecks += result.checks;
            totalFailures += result.failures.length;

            let status = AccessibilityStrings.accessibility.status.fail;

            if (result.failures.length === 0) {
               status = AccessibilityStrings.accessibility.status.pass;
            }

            console.log(FormatString.formatString(AccessibilityStrings.accessibility.messages.suiteResult, {
               status,
               suite: result.suite,
               checks: result.checks,
               elapsed,
            }));

            for (const failure of result.failures) {
               console.error(FormatString.formatString(AccessibilityStrings.accessibility.messages.failureBullet, {
                  failure,
               }));
            }
         }

         const totalElapsed = ((Date.now() - startTime) / 1000).toFixed(2);

         if (totalFailures > 0) {
            console.error(FormatString.formatString(AccessibilityStrings.accessibility.messages.checksFailed, {
               failures: totalFailures,
               checks: totalChecks,
               elapsed: totalElapsed,
            }));
            return 1;
         }

         console.log(FormatString.formatString(AccessibilityStrings.accessibility.messages.checksPassed, {
            checks: totalChecks,
            pages: runs.length,
            elapsed: totalElapsed,
         }));
         return 0;
      } finally {
         if (browser) {
            await browser.close();
         }

         await server.stop();
      }
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         AccessibilityRunner.main().then(code => {
            process.exit(code);
         }).catch(error => {
            console.error(error);
            process.exit(1);
         });
      }
   }
}
