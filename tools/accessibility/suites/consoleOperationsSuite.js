import { AccessibilityConfig } from '../accessibilityConfig.js';
import { AccessibilityMotionDisabler } from '../accessibilityMotionDisabler.js';
import { AccessibilityServer } from '../accessibilityServer.js';
import { AxeAuditor } from '../axeAuditor.js';
import { KeyboardAuditor } from '../keyboardAuditor.js';
import { ReflowAndZoomAuditor } from '../reflowAndZoomAuditor.js';
import { OpeningScheduleOverlapErrorType } from '../../../scripts/shared/enums/openingScheduleOverlapErrorType.js';
import { AccessibilityStrings } from '../../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../../scripts/strings/formatString.js';

export class ConsoleOperationsSuite {
   static PAGE_NAME = 'console-operations.html';

   static MENU_BUTTON_CLASS = 'console-operations-menu-btn';

   static MENU_BUTTON_SELECTOR = '.console-operations-menu-btn';

   static ACTIVE_MENU_BUTTON_SELECTOR = '.console-operations-menu-btn[tabindex="0"]';

   static WORKSPACE_SELECTOR = '#consoleOperationsWorkspace';

   static ACTIVE_PANEL_SELECTOR = '.console-operations-panel.active';

   static OFF_DISPLAY_MENU_BUTTON_SELECTOR = '#showOffDisplayForm';

   static OFF_DISPLAY_PANEL_SELECTOR = '#offDisplayPanel';

   static SPECIES_COMBOBOX_SELECTOR = '#offDisplayPanel input[role="combobox"]';

   static AUTOCOMPLETE_ITEM_SELECTOR = '.console-operations-autocomplete-item';

   static GUARDIANS_TALK_SCHEDULE_MENU_BUTTON_SELECTOR = '#showGuardiansTalkScheduleForm';

   static GUARDIANS_TALK_SCHEDULE_PANEL_SELECTOR = '#guardiansTalkSchedulePanel';

   static ADD_SCHEDULE_ROW_BUTTON_SELECTOR = '#guardiansTalkScheduleAddScheduleRow';

   static REMOVE_SCHEDULE_ROW_BUTTON_SELECTOR = '.console-operations-schedule-row-remove';

   static TIME_INPUT_SELECTOR = '#guardiansTalkSchedulePanel .console-operations-schedule-row-time input';

   static RESTAURANT_OPENING_SCHEDULE_MENU_BUTTON_SELECTOR = '#showRestaurantOpeningScheduleForm';

   static RESTAURANT_OPENING_SCHEDULE_PANEL_SELECTOR = '#restaurantOpeningSchedulePanel';

   static RESTAURANT_START_DATE_SELECTOR = '#restaurantOpeningScheduleStartDate';

   static RESTAURANT_END_DATE_SELECTOR = '#restaurantOpeningScheduleEndDate';

   static RESTAURANT_SELECT_SELECTOR = '#restaurantOpeningScheduleRestaurant';

   static RESTAURANT_SAVE_BUTTON_SELECTOR = '#submitRestaurantOpeningSchedule';

   static OVERLAP_DIALOG_SELECTOR = '[role="dialog"], [role="alertdialog"]';

   static OPEN_CALENDAR_SELECTOR = '.flatpickr-calendar.open';

   static SEARCH_PREFIX_LENGTH = 2;

   static async openPage(browser, baseUrl) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
      });

      await AccessibilityMotionDisabler.disableMotion(context);
      const page = await context.newPage();

      page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
      await AccessibilityServer.installWriteGuard(page, {
         '/set-restaurant-opening-schedule': async () => ({
            status: 200,
            body: {
               success: false,
               errorType: OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE,
            },
         }),
      });
      await page.goto(`${baseUrl}/console-operations.html`, { waitUntil: 'load' });

      return {
         context,
         page,
         menuReady: await ConsoleOperationsSuite.waitForMenuReady(page),
      };
   }

   static async waitForMenuReady(page) {
      return page.waitForSelector(ConsoleOperationsSuite.MENU_BUTTON_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingMenu(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.operationsMenuDidNotAppear, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
         })
      );
   }

   static async waitForCalendarOpen(page) {
      return page.waitForSelector(ConsoleOperationsSuite.OPEN_CALENDAR_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForAutocompleteSuggestions(page) {
      return page.waitForSelector(ConsoleOperationsSuite.AUTOCOMPLETE_ITEM_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForSpeciesCombobox(page) {
      return page.locator(ConsoleOperationsSuite.SPECIES_COMBOBOX_SELECTOR).first().waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForTimeInput(page) {
      return page.locator(ConsoleOperationsSuite.TIME_INPUT_SELECTOR).first().waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForAddScheduleRowButton(page) {
      return page.locator(ConsoleOperationsSuite.ADD_SCHEDULE_ROW_BUTTON_SELECTOR).first().waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForRemoveScheduleRowButton(page) {
      return page.locator(ConsoleOperationsSuite.REMOVE_SCHEDULE_ROW_BUTTON_SELECTOR).last().waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForRestaurantSelect(page) {
      return page.locator(ConsoleOperationsSuite.RESTAURANT_SELECT_SELECTOR).waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForRestaurantOption(page) {
      return page.locator(`${ConsoleOperationsSuite.RESTAURANT_SELECT_SELECTOR} option`).nth(1).waitFor({
         state: 'attached',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForActivePanel(page) {
      return page.waitForSelector(ConsoleOperationsSuite.ACTIVE_PANEL_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static async checkOperationsMenuNavigation(page, results) {
      await KeyboardAuditor.assertRovingTabindex(
         page,
         ConsoleOperationsSuite.MENU_BUTTON_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.operationsMenu,
         }),
         results
      );

      const firstMenuBtn = page.locator(ConsoleOperationsSuite.ACTIVE_MENU_BUTTON_SELECTOR).first();

      await firstMenuBtn.focus();
      await KeyboardAuditor.assertVisibleFocus(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.operationsMenuButton,
         }),
         results
      );

      const initialId = await firstMenuBtn.getAttribute('id');

      await page.keyboard.press('ArrowDown');
      await page.waitForTimeout(100);

      const nextInfo = await KeyboardAuditor.getActiveElementInfo(page);

      results.checks += 1;

      if (!nextInfo.className.includes(ConsoleOperationsSuite.MENU_BUTTON_CLASS) || nextInfo.id === initialId) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.arrowDownDidNotMoveFocus, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.operationsMenu,
            })
         );
      }

      await page.keyboard.press('Enter');

      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForActivePanel(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.operationsPanelDidNotOpen, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
         return;
      }

      await KeyboardAuditor.assertFocusInside(
         page,
         ConsoleOperationsSuite.WORKSPACE_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.openedOperationForm,
         }),
         results
      );
      await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.openedOperationForm, results);

      await page.keyboard.press('Shift+Tab');
      await page.waitForTimeout(150);
      await KeyboardAuditor.assertFocusMatches(
         page,
         `${ConsoleOperationsSuite.MENU_BUTTON_SELECTOR}#${nextInfo.id}`,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.openedOperationForm,
            detail: AccessibilityStrings.accessibility.details.shiftTabReturnsToMenuButton,
         }),
         results
      );
   }

   static async getSpeciesSearchPrefix(baseUrl) {
      const response = await AccessibilityServer.fetch(`${baseUrl}/get-animal-species-names`, {
         method: 'POST',
         headers: { 'content-type': 'application/json' },
         body: '{}',
      });
      const data = await response.json();
      const speciesName = data.species.find(name => String(name).trim().length >= ConsoleOperationsSuite.SEARCH_PREFIX_LENGTH);

      if (!speciesName) {
         return '';
      }

      return String(speciesName).trim().slice(0, ConsoleOperationsSuite.SEARCH_PREFIX_LENGTH);
   }

   static async openMenuPanel(page, buttonSelector, panelSelector) {
      await page.locator(buttonSelector).click();

      return page.waitForSelector(`${panelSelector}.active`, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingOperationsPanel(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.operationsPanelDidNotOpen, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
         })
      );
   }

   static async checkSpeciesAutocomplete(page, baseUrl, results) {
      if (!(await ConsoleOperationsSuite.openMenuPanel(
         page,
         ConsoleOperationsSuite.OFF_DISPLAY_MENU_BUTTON_SELECTOR,
         ConsoleOperationsSuite.OFF_DISPLAY_PANEL_SELECTOR
      ))) {
         ConsoleOperationsSuite.recordMissingOperationsPanel(results);
         return;
      }

      const combobox = page.locator(ConsoleOperationsSuite.SPECIES_COMBOBOX_SELECTOR).first();

      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForSpeciesCombobox(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.speciesCombobox,
            })
         );
         return;
      }

      const searchPrefix = await ConsoleOperationsSuite.getSpeciesSearchPrefix(baseUrl);

      results.checks += 1;

      if (!searchPrefix) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesSearchPrefixDidNotAppear, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
         return;
      }

      await combobox.click();
      await combobox.fill(searchPrefix);
      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForAutocompleteSuggestions(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.autocompleteSuggestionsDidNotAppear, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
      } else {
         const listboxId = await combobox.getAttribute('aria-controls');

         if (!listboxId) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.comboboxMissingAriaControls, {
                  pageName: ConsoleOperationsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.speciesAutocomplete,
               })
            );
         }

         await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.speciesAutocompleteOpen, results);

         await page.keyboard.press('ArrowDown');
         await page.keyboard.press('Enter');
         await page.waitForTimeout(150);

         const selectedVal = await combobox.inputValue();

         results.checks += 1;

         if (selectedVal.trim().length <= ConsoleOperationsSuite.SEARCH_PREFIX_LENGTH) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.enterDidNotSelectSuggestion, {
                  pageName: ConsoleOperationsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.speciesAutocomplete,
                  value: selectedVal,
               })
            );
         }
      }

      await combobox.fill(searchPrefix);

      if (!(await ConsoleOperationsSuite.waitForAutocompleteSuggestions(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.autocompleteSuggestionsDidNotAppear, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
      }

      await page.keyboard.press('Tab');
      await page.waitForTimeout(150);

      const afterTab = await KeyboardAuditor.getActiveElementInfo(page);

      results.checks += 1;

      if (afterTab.isBody) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.tabDroppedFocusToBody, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.speciesAutocomplete,
            })
         );
      }
   }

   static async checkRecurringRowsAndTimePicker(page, results) {
      if (!(await ConsoleOperationsSuite.openMenuPanel(
         page,
         ConsoleOperationsSuite.GUARDIANS_TALK_SCHEDULE_MENU_BUTTON_SELECTOR,
         ConsoleOperationsSuite.GUARDIANS_TALK_SCHEDULE_PANEL_SELECTOR
      ))) {
         ConsoleOperationsSuite.recordMissingOperationsPanel(results);
         return;
      }

      const addRowBtn = page.locator(ConsoleOperationsSuite.ADD_SCHEDULE_ROW_BUTTON_SELECTOR).first();

      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForAddScheduleRowButton(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.addScheduleRowButton,
            })
         );
      } else {
         await addRowBtn.click();
         await page.waitForTimeout(150);

         const removeRowBtn = page.locator(ConsoleOperationsSuite.REMOVE_SCHEDULE_ROW_BUTTON_SELECTOR).last();

         results.checks += 1;

         if (!(await ConsoleOperationsSuite.waitForRemoveScheduleRowButton(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
                  pageName: ConsoleOperationsSuite.PAGE_NAME,
                  controlName: AccessibilityStrings.accessibility.controls.removeScheduleRowButton,
               })
            );
         } else {
            await removeRowBtn.click();
            await page.waitForTimeout(150);
            await KeyboardAuditor.assertFocusInside(
               page,
               ConsoleOperationsSuite.GUARDIANS_TALK_SCHEDULE_PANEL_SELECTOR,
               FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
                  pageName: ConsoleOperationsSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.scheduleRowRemoval,
               }),
               results
            );
         }
      }

      const timeInput = page.locator(ConsoleOperationsSuite.TIME_INPUT_SELECTOR).first();

      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForTimeInput(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.timeInput,
            })
         );
         return;
      }

      await timeInput.focus();
      await page.keyboard.press('Enter');
      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForCalendarOpen(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.timePickerDidNotOpen, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
      } else {
         await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.timePickerOpen, results);
         await page.keyboard.press('Escape');
         await page.waitForTimeout(150);
      }
   }

   static async checkDatePickerAndOverlapDialog(page, results) {
      if (!(await ConsoleOperationsSuite.openMenuPanel(
         page,
         ConsoleOperationsSuite.RESTAURANT_OPENING_SCHEDULE_MENU_BUTTON_SELECTOR,
         ConsoleOperationsSuite.RESTAURANT_OPENING_SCHEDULE_PANEL_SELECTOR
      ))) {
         ConsoleOperationsSuite.recordMissingOperationsPanel(results);
         return;
      }
      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForRestaurantSelect(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.restaurantSelect,
            })
         );
         return;
      }

      await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.restaurantOpeningScheduleForm, results);

      const startDateInput = page.locator(ConsoleOperationsSuite.RESTAURANT_START_DATE_SELECTOR);

      await startDateInput.focus();
      await page.keyboard.press('Enter');
      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForCalendarOpen(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.datePickerDidNotOpen, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
            })
         );
      } else {
         await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.datePickerOpen, results);
         await page.keyboard.press('Escape');
         await page.waitForTimeout(150);
      }

      const restaurantSelect = page.locator(ConsoleOperationsSuite.RESTAURANT_SELECT_SELECTOR);
      const restaurantOption = restaurantSelect.locator('option').nth(1);

      results.checks += 1;

      if (!(await ConsoleOperationsSuite.waitForRestaurantOption(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.restaurantOption,
            })
         );
      } else {
         const val = await restaurantOption.getAttribute('value');

         if (!val) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
                  pageName: ConsoleOperationsSuite.PAGE_NAME,
                  controlName: AccessibilityStrings.accessibility.controls.restaurantOption,
               })
            );
         } else {
            await restaurantSelect.selectOption(val);
         }
      }

      await page.evaluate(({ startDateSelector, endDateSelector }) => {
         const startEl = globalThis.document.querySelector(startDateSelector);
         const endEl = globalThis.document.querySelector(endDateSelector);

         if (startEl && startEl._flatpickr) {
            startEl._flatpickr.setDate('2026-07-01', true);
         }

         if (endEl && endEl._flatpickr) {
            endEl._flatpickr.setDate('2026-07-31', true);
         }
      }, {
         startDateSelector: ConsoleOperationsSuite.RESTAURANT_START_DATE_SELECTOR,
         endDateSelector: ConsoleOperationsSuite.RESTAURANT_END_DATE_SELECTOR,
      });

      const saveBtn = page.locator(ConsoleOperationsSuite.RESTAURANT_SAVE_BUTTON_SELECTOR);

      await saveBtn.click();
      await page.waitForTimeout(300);

      const overlapDialog = page.locator(ConsoleOperationsSuite.OVERLAP_DIALOG_SELECTOR).first();

      results.checks += 1;

      if (await overlapDialog.count() === 0 || !(await overlapDialog.isVisible())) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.overlapDialogDidNotOpen, {
               pageName: ConsoleOperationsSuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.overlapDialog,
            })
         );
         return;
      }

      await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.overlapDialog, results);
      await KeyboardAuditor.assertBackgroundInert(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.overlapDialog,
         }),
         results
      );
      await ReflowAndZoomAuditor.checkMobileReflow(
         page,
         ConsoleOperationsSuite.PAGE_NAME,
         AccessibilityStrings.accessibility.states.overlapDialog,
         results
      );
      await ReflowAndZoomAuditor.checkZoom200(
         page,
         ConsoleOperationsSuite.PAGE_NAME,
         AccessibilityStrings.accessibility.states.overlapDialog,
         results
      );
      await ReflowAndZoomAuditor.restoreDesktopViewport(page);

      await page.keyboard.press('Escape');
      await page.waitForTimeout(150);
      await KeyboardAuditor.assertFocusMatches(
         page,
         ConsoleOperationsSuite.RESTAURANT_SAVE_BUTTON_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
            pageName: ConsoleOperationsSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.overlapDialog,
            detail: AccessibilityStrings.accessibility.details.escapeRestoresFocusToSave,
         }),
         results
      );
   }

   static async run(browser, baseUrl) {
      const results = {
         suite: ConsoleOperationsSuite.PAGE_NAME,
         checks: 0,
         failures: [],
      };
      const { context, page, menuReady } = await ConsoleOperationsSuite.openPage(browser, baseUrl);

      try {
         if (!menuReady) {
            ConsoleOperationsSuite.recordMissingMenu(results);
         } else {
            await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultLoad, results);
            await ConsoleOperationsSuite.checkOperationsMenuNavigation(page, results);
            await ConsoleOperationsSuite.checkSpeciesAutocomplete(page, baseUrl, results);
            await ConsoleOperationsSuite.checkRecurringRowsAndTimePicker(page, results);
            await ConsoleOperationsSuite.checkDatePickerAndOverlapDialog(page, results);

            await ReflowAndZoomAuditor.checkMobileReflow(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.mobile320, results);

            await ReflowAndZoomAuditor.checkZoom200(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, ConsoleOperationsSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.zoom200, results);

            await ReflowAndZoomAuditor.restoreDesktopViewport(page);
         }
      } finally {
         await context.close();
      }

      return results;
   }
}
