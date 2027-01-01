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

   static LIST_READY_SELECTOR = '.list .list-button';

   static LIST_CHOICE_SELECTOR = '.list .list-button:not(.back-button)';

   static LIST_BACK_SELECTOR = '.list .back-button';

   static DETAIL_NAME_SELECTOR = '.animal-species-name';

   static DETAIL_BACK_SELECTOR = '.animal-info-back-button';

   static ANIMAL_IMAGE_SELECTOR = '.list-image[src*="/icons/animals/"]';

   static MAX_LIST_DEPTH = 3;

   static async openPage(browser, baseUrl) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
      });

      await AccessibilityMotionDisabler.disableMotion(context);
      const page = await context.newPage();

      page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
      await AccessibilityServer.installWriteGuard(page);

      const pageLoaded = await AnimalsSuite.waitForPageLoad(page, `${baseUrl}/${AnimalsSuite.PAGE_NAME}`);

      return {
         context,
         page,
         pageLoaded,
         listReady: pageLoaded ? await AnimalsSuite.waitForListReady(page) : false,
      };
   }

   static async waitForPageLoad(page, url) {
      return page.goto(url, {
         waitUntil: 'load',
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordPageDidNotLoad(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.pageDidNotLoad, {
            pageName: AnimalsSuite.PAGE_NAME,
         })
      );
   }

   static async waitForListReady(page) {
      return page.waitForSelector(AnimalsSuite.LIST_READY_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingList(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.listDidNotAppear, {
            pageName: AnimalsSuite.PAGE_NAME,
         })
      );
   }

   static async isDetailVisible(page) {
      return await page.locator(AnimalsSuite.DETAIL_NAME_SELECTOR).count() > 0;
   }

   static becomesVisible(locator) {
      return locator.waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForListChange(page, previousText) {
      return page.waitForFunction(({ listSelector, previousText: previousListText }) => {
         const list = globalThis.document.querySelector(listSelector);

         return Boolean(
            list
            && list.querySelector('button')
            && list.innerText !== previousListText
         );
      }, {
         listSelector: AnimalsSuite.LIST_SELECTOR,
         previousText,
      }, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static recordListDidNotChange(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.listDidNotChange, {
            pageName: AnimalsSuite.PAGE_NAME,
         })
      );
   }

   static async activateFirstChoice(page) {
      const previousText = await page.locator(AnimalsSuite.LIST_SELECTOR).innerText();
      const choice = page.locator(AnimalsSuite.LIST_CHOICE_SELECTOR).first();

      await choice.focus();
      await page.keyboard.press('Enter');
      return await AnimalsSuite.waitForListChange(page, previousText);
   }

   static async returnToRegions(page, results) {
      while (await page.locator(AnimalsSuite.DETAIL_BACK_SELECTOR).count() > 0
         || await page.locator(AnimalsSuite.LIST_BACK_SELECTOR).count() > 0) {
         const previousText = await page.locator(AnimalsSuite.LIST_SELECTOR).innerText();
         const detailBack = page.locator(AnimalsSuite.DETAIL_BACK_SELECTOR);
         const listBack = page.locator(AnimalsSuite.LIST_BACK_SELECTOR);

         if (await detailBack.count() > 0) {
            await detailBack.focus();
            await page.keyboard.press('Enter');
         } else {
            await listBack.focus();
            await page.keyboard.press('Enter');
         }

         if (!(await AnimalsSuite.waitForListChange(page, previousText))) {
            AnimalsSuite.recordListDidNotChange(results);
            return;
         }
      }
   }

   static async checkAnimalDetail(page, results) {
      let animalName = '';

      for (let depth = 0; depth < AnimalsSuite.MAX_LIST_DEPTH; depth += 1) {
         if (await AnimalsSuite.isDetailVisible(page)) {
            break;
         }

         const choice = page.locator(AnimalsSuite.LIST_CHOICE_SELECTOR).first();

         if (!(await AnimalsSuite.becomesVisible(choice))) {
            results.checks += 1;
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
                  pageName: AnimalsSuite.PAGE_NAME,
                  controlName: AccessibilityStrings.accessibility.controls.listChoice,
               })
            );
            break;
         }

         const onAnimalList = await page.locator(AnimalsSuite.ANIMAL_IMAGE_SELECTOR).count() > 0;

         await choice.focus();

         if (onAnimalList) {
            animalName = (await choice.innerText()).trim();
            await KeyboardAuditor.assertVisibleFocus(
               page,
               FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
                  pageName: AnimalsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.animalListButton,
               }),
               results
            );
         }

         if (!(await AnimalsSuite.activateFirstChoice(page))) {
            AnimalsSuite.recordListDidNotChange(results);
            break;
         }
      }

      results.checks += 1;

      if (!await AnimalsSuite.isDetailVisible(page)) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.animalDetailsDidNotOpen, {
               pageName: AnimalsSuite.PAGE_NAME,
            })
         );
         await AnimalsSuite.returnToRegions(page, results);
         return;
      }

      await AxeAuditor.audit(
         page,
         AnimalsSuite.PAGE_NAME,
         AccessibilityStrings.accessibility.states.animalDetails,
         results
      );
      await KeyboardAuditor.assertFocusInside(
         page,
         AnimalsSuite.LIST_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: AnimalsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.animalDetails,
         }),
         results
      );
      await KeyboardAuditor.assertVisibleFocus(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: AnimalsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.animalDetails,
         }),
         results
      );

      const previousText = await page.locator(AnimalsSuite.LIST_SELECTOR).innerText();

      await page.locator(AnimalsSuite.DETAIL_BACK_SELECTOR).focus();
      await page.keyboard.press('Enter');

      if (!(await AnimalsSuite.waitForListChange(page, previousText))) {
         AnimalsSuite.recordListDidNotChange(results);
         await AnimalsSuite.returnToRegions(page, results);
         return;
      }

      await KeyboardAuditor.assertFocusInside(
         page,
         AnimalsSuite.LIST_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
            pageName: AnimalsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.animalDetails,
            detail: AccessibilityStrings.accessibility.details.backRestoresFocus,
         }),
         results
      );

      results.checks += 1;

      if (!animalName) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.animalNameDidNotAppear, {
               pageName: AnimalsSuite.PAGE_NAME,
            })
         );
      } else {
         const focusedLabel = await page.evaluate(() => {
            const active = globalThis.document.activeElement;

            return active ? String(active.textContent).trim() : '';
         });

         if (focusedLabel !== animalName) {
            const info = await KeyboardAuditor.getActiveElementInfo(page);

            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.focusNotMatching, {
                  context: FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
                     pageName: AnimalsSuite.PAGE_NAME,
                     stateName: AccessibilityStrings.accessibility.states.animalDetails,
                     detail: AccessibilityStrings.accessibility.details.backRestoresFocus,
                  }),
                  selector: animalName,
                  tagName: info.tagName,
                  id: info.id,
                  className: info.className,
               })
            );
         }
      }

      await AnimalsSuite.returnToRegions(page, results);
   }

   static async run(browser, baseUrl) {
      const results = {
         suite: AnimalsSuite.PAGE_NAME,
         checks: 0,
         failures: [],
      };
      const { context, page, pageLoaded, listReady } = await AnimalsSuite.openPage(browser, baseUrl);

      try {
         if (!pageLoaded) {
            AnimalsSuite.recordPageDidNotLoad(results);
         } else if (!listReady) {
            AnimalsSuite.recordMissingList(results);
         } else {
            await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultLoad, results);
            await AnimalsSuite.checkAnimalDetail(page, results);

            await ReflowAndZoomAuditor.checkMobileReflow(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.mobile320, results);

            await ReflowAndZoomAuditor.checkZoom200(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, AnimalsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.zoom200, results);

            await ReflowAndZoomAuditor.restoreDesktopViewport(page);
         }
      } finally {
         await context.close();
      }

      return results;
   }
}
