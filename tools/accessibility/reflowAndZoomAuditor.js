import { AccessibilityConfig } from './accessibilityConfig.js';
import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class ReflowAndZoomAuditor {
   static OVERFLOW_TOLERANCE_PX = 1;

   static VISIBLE_DIALOG_SELECTORS = Object.freeze([
      '[role="dialog"]',
      '[role="alertdialog"]',
      '.species-modal',
      '.tzg-popup.tzg-notice',
      '.console-operations-overlap-dialog',
   ]);

   static async checkViewportFit(page, pageName, stateName, results) {
      results.checks += 1;
      const metrics = await page.evaluate(selectors => {
         const docEl = globalThis.document.documentElement;
         const clientWidth = docEl.clientWidth;
         const scrollWidth = docEl.scrollWidth;
         const clippedDialogs = [];

         for (const selector of selectors) {
            const nodes = Array.from(globalThis.document.querySelectorAll(selector));

            for (const node of nodes) {
               const style = globalThis.getComputedStyle(node);

               if (style.display === 'none' || style.visibility === 'hidden') {
                  continue;
               }

               const rect = node.getBoundingClientRect();

               if (rect.width === 0 || rect.height === 0) {
                  continue;
               }

               if (rect.left < -1 || rect.right > clientWidth + 1) {
                  clippedDialogs.push({
                     selector,
                     left: Math.round(rect.left),
                     right: Math.round(rect.right),
                  });
               }
            }
         }

         return {
            clientWidth,
            scrollWidth,
            clippedDialogs,
         };
      }, [...ReflowAndZoomAuditor.VISIBLE_DIALOG_SELECTORS]);

      if (metrics.scrollWidth > metrics.clientWidth + ReflowAndZoomAuditor.OVERFLOW_TOLERANCE_PX) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.horizontalOverflow, {
               pageName,
               stateName,
               scrollWidth: metrics.scrollWidth,
               clientWidth: metrics.clientWidth,
            })
         );
      }

      for (const clippedDialog of metrics.clippedDialogs) {
         const dialogIssue = FormatString.formatString(AccessibilityStrings.accessibility.messages.clippedDialog, {
            selector: clippedDialog.selector,
            left: clippedDialog.left,
            right: clippedDialog.right,
            viewport: metrics.clientWidth,
         });

         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.dialogOverflowsViewport, {
               pageName,
               stateName,
               dialogIssue,
            })
         );
      }
   }

   static async checkMobileReflow(page, pageName, stateName, results) {
      await page.setViewportSize(AccessibilityConfig.VIEWPORTS.MOBILE_320);
      await page.waitForTimeout(150);
      const mobileStateName = FormatString.formatString(AccessibilityStrings.accessibility.states.mobile320Suffix, {
         stateName,
      });

      await ReflowAndZoomAuditor.checkViewportFit(page, pageName, mobileStateName, results);
   }

   static async checkZoom200(page, pageName, stateName, results) {
      await page.setViewportSize(AccessibilityConfig.VIEWPORTS.ZOOM_200);
      await page.waitForTimeout(150);
      const zoomStateName = FormatString.formatString(AccessibilityStrings.accessibility.states.zoom200Suffix, {
         stateName,
      });

      await ReflowAndZoomAuditor.checkViewportFit(page, pageName, zoomStateName, results);
   }

   static async restoreDesktopViewport(page) {
      await page.setViewportSize(AccessibilityConfig.VIEWPORTS.DESKTOP);
      await page.waitForTimeout(100);
   }
}
