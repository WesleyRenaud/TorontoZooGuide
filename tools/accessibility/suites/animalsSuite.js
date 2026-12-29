import { AccessibilityConfig } from '../accessibilityConfig.js';
import { AccessibilityMotionDisabler } from '../accessibilityMotionDisabler.js';
import { AccessibilityServer } from '../accessibilityServer.js';
import { AxeAuditor } from '../axeAuditor.js';
import { KeyboardAuditor } from '../keyboardAuditor.js';
import { ReflowAndZoomAuditor } from '../reflowAndZoomAuditor.js';
import { AccessibilityStrings } from '../../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../../scripts/strings/formatString.js';

export class AnimalsSuite {
   static PAGE_NAME = 'animals.html';

   static LIST_SELECTOR = '.list';

   static LIST_READY_SELECTOR = '.list button, .list a, .animal-card';

   static CARD_BUTTON_SELECTOR = '.list button, .animal-card button';

   static MODAL_SELECTOR = '[role="dialog"], #speciesOverlay';

   static async openPage(browser, baseUrl) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
      });

      await AccessibilityMotionDisabler.disableMotion(context);
      const page = await context.newPage();

      page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
      await AccessibilityServer.installWriteGuard(page);
      await page.goto(`${baseUrl}/animals.html`, { waitUntil: 'load' });
      await page.waitForSelector(AnimalsSuite.LIST_READY_SELECTOR, { timeout: 15000 });

      return { context, page };
   }

   static async checkSpeciesModal(page, results) {
      const firstCardTrigger = page.locator(AnimalsSuite.CARD_BUTTON_SELECTOR).first();

      if (await firstCardTrigger.count() > 0) {
         await firstCardTrigger.focus();
         await KeyboardAuditor.assertVisibleFocus(
            page,
            FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
               pageName: AnimalsSuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.speciesCardButton,
            }),
            results
         );
         await page.keyboard.press('Enter');
         await page.waitForTimeout(250);

         const modalVisible = await page.evaluate(modalSelector => {
            const modal = globalThis.document.querySelector(modalSelector);

            if (!modal) {
               return false;
            }

            const style = globalThis.getComputedStyle(modal);

            return !modal.hidden && style.display !== 'none';
         }, AnimalsSuite.MODAL_SELECTOR);

         if (modalVisible) {
            await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.speciesDetailsModal, results);
            await KeyboardAuditor.assertBackgroundInert(
               page,
               FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
                  pageName: AnimalsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
               }),
               results
            );
            await page.keyboard.press('Escape');
            await page.waitForTimeout(150);
            await KeyboardAuditor.assertFocusInside(
               page,
               AnimalsSuite.LIST_SELECTOR,
               FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
                  pageName: AnimalsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
                  detail: AccessibilityStrings.accessibility.details.escapeRestoresFocus,
               }),
               results
            );
         }
      }
   }

   static async run(browser, baseUrl) {
      const results = {
         suite: AnimalsSuite.PAGE_NAME,
         checks: 0,
         failures: [],
      };
      const { context, page } = await AnimalsSuite.openPage(browser, baseUrl);

      try {
         await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultLoad, results);
         await AnimalsSuite.checkSpeciesModal(page, results);

         await ReflowAndZoomAuditor.checkMobileReflow(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
         await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.mobile320, results);

         await ReflowAndZoomAuditor.checkZoom200(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
         await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.zoom200, results);

         await ReflowAndZoomAuditor.restoreDesktopViewport(page);
      } finally {
         await context.close();
      }

      return results;
   }
}
