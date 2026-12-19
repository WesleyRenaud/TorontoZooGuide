import { AccessibilityConfig } from './accessibilityConfig.js';
import { ContrastAllowlist } from './contrastAllowlist.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class AxeAuditor {
   static AXE_SCRIPT_PATH = path.resolve(process.cwd(), 'node_modules/axe-core/axe.min.js');

   static cachedSource = null;

   static getAxeSource() {
      if (AxeAuditor.cachedSource === null) {
         AxeAuditor.cachedSource = fs.readFileSync(AxeAuditor.AXE_SCRIPT_PATH, 'utf8');
      }

      return AxeAuditor.cachedSource;
   }

   static async ensureAxeInjected(page) {
      const hasAxe = await page.evaluate(() => Boolean(globalThis.axe));

      if (hasAxe) {
         return;
      }

      await page.addScriptTag({ content: AxeAuditor.getAxeSource() });
   }

   static formatNodeFailure(pageName, stateName, violation, node) {
      const selector = ContrastAllowlist.getTargetSelector(node);
      let detail = violation.help;

      if (node.failureSummary) {
         detail = String(node.failureSummary).replace(/\s+/g, ' ').trim();
      }

      return FormatString.formatString(AccessibilityStrings.accessibility.messages.axeNodeFailure, {
         pageName,
         stateName,
         ruleId: violation.id,
         selector,
         detail,
      });
   }

   static async audit(page, pageName, stateName, results) {
      results.checks += 1;
      await page.mouse.move(0, 0);
      await AxeAuditor.ensureAxeInjected(page);

      const axeResults = await page.evaluate(async tags => {
         return globalThis.axe.run(globalThis.document, {
            runOnly: {
               type: 'tag',
               values: tags,
            },
         });
      }, [...AccessibilityConfig.WCAG_TAGS]);

      for (const violation of axeResults.violations) {
         for (const node of violation.nodes) {
            if (violation.id === 'color-contrast' && ContrastAllowlist.isAllowlistedContrastNode(node)) {
               continue;
            }

            results.failures.push(
               AxeAuditor.formatNodeFailure(pageName, stateName, violation, node)
            );
         }
      }
   }
}
