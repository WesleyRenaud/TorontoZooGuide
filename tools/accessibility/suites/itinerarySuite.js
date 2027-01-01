import { AccessibilityConfig } from '../accessibilityConfig.js';
import { AccessibilityMotionDisabler } from '../accessibilityMotionDisabler.js';
import { AccessibilityServer } from '../accessibilityServer.js';
import { AxeAuditor } from '../axeAuditor.js';
import { KeyboardAuditor } from '../keyboardAuditor.js';
import { ReflowAndZoomAuditor } from '../reflowAndZoomAuditor.js';
import { ItineraryPanelView } from '../../../scripts/itinerary/panel/components/itineraryPanelView.js';
import { SectionConfigs } from '../../../scripts/itinerary/panel/sectionConfigs.js';
import { ItineraryErrorType } from '../../../scripts/shared/enums/itineraryErrorType.js';
import { ItinerarySaveIssueItemType } from '../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { AccessibilityStrings } from '../../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../../scripts/strings/formatString.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

export class ItinerarySuite {
   static PAGE_NAME = 'itinerary.html';

   static FLOW_SELECTOR = '#itineraryFlow';

   static GUARDIANS_TALK_SECTION_TOGGLE_SELECTOR = `[aria-controls$="-${SectionConfigs.ITINERARY_PANEL_SECTION_KEYS.guardiansTalks}"]`;

   static DAY_PLANNER_VIEW_BUTTON_SELECTOR = `.itin-panel-view-toggle-button[data-view="${ItineraryPanelView.ITINERARY_PANEL_VIEWS.dayPlanner}"]`;

   static LIST_VIEW_BUTTON_SELECTOR = `.itin-panel-view-toggle-button[data-view="${ItineraryPanelView.ITINERARY_PANEL_VIEWS.list}"]`;

   static EDIT_BUTTON_SELECTOR = '.itin-panel-edit-btn';

   static VISIT_DATE_INPUT_SELECTOR = '#itinVisitDate';

   static NEXT_BUTTON_SELECTOR = '#itineraryFlow .itin-next';

   static REGION_CHOICE_SELECTOR = '#itineraryFlow .itin-region-choice-row';

   static FINISH_BUTTON_SELECTOR = '#itineraryFlow .itin-finish';

   static NOTICE_POPUP_SELECTOR = '.tzg-popup.tzg-notice';

   static CONFIRM_POPUP_SELECTOR = '.tzg-popup.tzg-confirm';

   static CONFIRM_DIALOG_BUTTON_SELECTOR = '.tzg-popup.tzg-confirm [role="dialog"] button';

   static SPECIES_LINK_SELECTOR = '.itin-panel-item .species-link';

   static SPECIES_OVERLAY_SELECTOR = '#speciesOverlay';

   static OPEN_SPECIES_OVERLAY_SELECTOR = '#speciesOverlay:not(.hidden)';

   static SPECIES_NAME_SELECTOR = '#speciesOverlay .animal-species-name';

   static SPECIES_LINK_TAB_LIMIT = 50;

   static FIXTURE_SPECIES = 'African Lion';

   static FIXTURE_EXHIBIT = 'Africa Savanna';

   static FIXTURE_ANIMAL_TYPE = 'animal';

   static async fetchLiveItinerary(baseUrl) {
      const response = await AccessibilityServer.fetch(`${baseUrl}/get-itinerary`, {
         method: 'POST',
         headers: { 'content-type': 'application/json' },
         body: '{}',
      });

      return response.json();
   }

   static hasSavedAnimals(liveItinerary) {
      return Array.isArray(liveItinerary.itinerary?.animals)
         && liveItinerary.itinerary.animals.length > 0;
   }

   static async fetchFixtureAnimal(baseUrl) {
      const response = await AccessibilityServer.fetch(`${baseUrl}/get-animal-information`, {
         method: 'POST',
         headers: { 'content-type': 'application/json' },
         body: JSON.stringify({
            species: ItinerarySuite.FIXTURE_SPECIES,
            exhibit: ItinerarySuite.FIXTURE_EXHIBIT,
         }),
      });
      const data = await response.json();
      const animal = data.information?.[0];

      if (!animal) {
         return null;
      }

      return {
         ...animal,
         type: ItinerarySuite.FIXTURE_ANIMAL_TYPE,
      };
   }

   static buildFutureDatedItineraryResponse(liveItinerary, fixtureAnimal = null) {
      const tomorrow = VisitDateValidator.addLocalCalendarDays(VisitDateValidator.getToday(), 1);
      const itinerary = liveItinerary.itinerary ?? {};
      const animals = ItinerarySuite.hasSavedAnimals(liveItinerary)
         ? itinerary.animals
         : [fixtureAnimal].filter(Boolean);

      return {
         status: 200,
         body: {
            ...liveItinerary,
            itinerary: {
               ...itinerary,
               date: VisitDateValidator.toISODate(tomorrow),
               animals,
            },
         },
      };
   }

   static buildGuardiansTalkConflictItem(itinerary) {
      const guardiansTalk = itinerary.guardians_talks[0];

      if (!guardiansTalk) {
         return {
            item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
            name: '',
            location: '',
            start_time: '',
            end_time: '',
         };
      }

      return {
         item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
         name: guardiansTalk.name,
         location: guardiansTalk.location,
         start_time: guardiansTalk.start_time,
         end_time: guardiansTalk.end_time,
      };
   }

   static buildWildEncounterConflictItem(itinerary, guardiansTalkItem) {
      const wildEncounter = itinerary.wild_encounters[0];

      if (!wildEncounter) {
         return {
            item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
            name: '',
            meeting_spot: '',
            start_time: guardiansTalkItem.start_time,
            end_time: guardiansTalkItem.end_time,
         };
      }

      return {
         item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
         name: wildEncounter.name,
         meeting_spot: wildEncounter.meeting_spot,
         start_time: wildEncounter.start_time,
         end_time: wildEncounter.end_time,
      };
   }

   static buildConflictResponse(itinerary) {
      const guardiansTalkItem = ItinerarySuite.buildGuardiansTalkConflictItem(itinerary);
      const wildEncounterItem = ItinerarySuite.buildWildEncounterConflictItem(itinerary, guardiansTalkItem);

      return {
         status: 200,
         body: {
            status: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
            reasons: [
               {
                  code: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
                  items: [
                     guardiansTalkItem,
                     wildEncounterItem,
                  ],
               },
            ],
         },
      };
   }

   static async openPage(browser, baseUrl) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
      });

      await AccessibilityMotionDisabler.disableMotion(context);
      const page = await context.newPage();
      const liveItinerary = await ItinerarySuite.fetchLiveItinerary(baseUrl);

      page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
      const fixtureAnimal = ItinerarySuite.hasSavedAnimals(liveItinerary)
         ? null
         : await ItinerarySuite.fetchFixtureAnimal(baseUrl);
      const customRoutes = {
         '/set-itinerary': async () => ItinerarySuite.buildConflictResponse(liveItinerary.itinerary),
         '/get-itinerary': async () => ItinerarySuite.buildFutureDatedItineraryResponse(
            liveItinerary,
            fixtureAnimal
         ),
      };

      await AccessibilityServer.installWriteGuard(page, customRoutes);
      await page.goto(`${baseUrl}/itinerary.html`, { waitUntil: 'load' });

      const flowReady = await ItinerarySuite.waitForFlowReady(page);

      if (flowReady) {
         await page.waitForTimeout(300);
      }

      return {
         context,
         page,
         flowReady,
      };
   }

   static async waitForFlowReady(page) {
      return page.waitForSelector(ItinerarySuite.FLOW_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingFlow(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.itineraryFlowDidNotAppear, {
            pageName: ItinerarySuite.PAGE_NAME,
         })
      );
   }

   static async checkListAndDayPlannerViews(page, results) {
      await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.initialView, results);

      const guardiansToggle = page.locator(ItinerarySuite.GUARDIANS_TALK_SECTION_TOGGLE_SELECTOR).first();

      if (await ItinerarySuite.becomesVisible(guardiansToggle)) {
         await guardiansToggle.focus();
         await page.keyboard.press('Enter');
         await page.waitForTimeout(150);
         await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.guardiansToggled, results);
         await page.keyboard.press('Space');
         await page.waitForTimeout(150);
      } else {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.guardiansTalkSectionToggle
         );
      }

      const dayPlannerButton = page.locator(ItinerarySuite.DAY_PLANNER_VIEW_BUTTON_SELECTOR).first();

      if (await ItinerarySuite.becomesVisible(dayPlannerButton)) {
         await dayPlannerButton.click();
         await page.waitForTimeout(250);
         await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.dayPlannerView, results);

         const listViewButton = page.locator(ItinerarySuite.LIST_VIEW_BUTTON_SELECTOR).first();

         if (await ItinerarySuite.becomesVisible(listViewButton)) {
            await listViewButton.click();
            await page.waitForTimeout(200);
         } else {
            ItinerarySuite.recordMissingControl(
               results,
               AccessibilityStrings.accessibility.controls.listViewButton
            );
         }
      } else {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.dayPlannerViewButton
         );
      }
   }

   static becomesVisible(locator) {
      return locator.waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingControl(results, controlName) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
            pageName: ItinerarySuite.PAGE_NAME,
            controlName,
         })
      );
   }

   static async waitForWizardVisitDate(page) {
      return page.locator(ItinerarySuite.VISIT_DATE_INPUT_SELECTOR).waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static async setWizardVisitDate(page, isoDate) {
      if (!(await ItinerarySuite.waitForWizardVisitDate(page))) {
         return false;
      }

      await page.evaluate(({ selector, isoDate: visitDate }) => {
         const input = globalThis.document.querySelector(selector);

         if (input && input._flatpickr) {
            input._flatpickr.setDate(visitDate, true);
         }
      }, {
         selector: ItinerarySuite.VISIT_DATE_INPUT_SELECTOR,
         isoDate,
      });

      return true;
   }

   static async waitForSpeciesName(page) {
      return page.waitForSelector(ItinerarySuite.SPECIES_NAME_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static recordSpeciesNameDidNotAppear(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesNameDidNotAppear, {
            pageName: ItinerarySuite.PAGE_NAME,
         })
      );
   }

   static async waitForSpeciesOverlayClosed(page) {
      return page.waitForFunction(overlaySelector => {
         const overlay = globalThis.document.querySelector(overlaySelector);

         if (!overlay) {
            return true;
         }

         const style = globalThis.getComputedStyle(overlay);

         return overlay.classList.contains('hidden') || style.display === 'none';
      }, ItinerarySuite.SPECIES_OVERLAY_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static recordSpeciesDetailsDidNotClose(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotClose, {
            pageName: ItinerarySuite.PAGE_NAME,
         })
      );
   }

   static async closeSpeciesOverlayIfOpen(page, results) {
      if (!await ItinerarySuite.isSpeciesOverlayOpen(page)) {
         return true;
      }

      await page.keyboard.press('Escape');

      if (!(await ItinerarySuite.waitForSpeciesOverlayClosed(page))) {
         ItinerarySuite.recordSpeciesDetailsDidNotClose(results);
         return false;
      }

      results.checks += 1;
      return true;
   }

   static async checkBuilderAndConflicts(page, results) {
      await ItinerarySuite.closeSpeciesOverlayIfOpen(page, results);

      const editButton = page.locator(ItinerarySuite.EDIT_BUTTON_SELECTOR).first();

      if (!(await ItinerarySuite.becomesVisible(editButton))) {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.editItineraryButton
         );
         return;
      }

      await editButton.click();

      if (!(await ItinerarySuite.setWizardVisitDate(
         page,
         VisitDateValidator.toISODate(
            VisitDateValidator.addLocalCalendarDays(VisitDateValidator.getToday(), 2)
         )
      ))) {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.dateInput
         );
         return;
      }

      results.checks += 1;

      const nextButton = page.locator(ItinerarySuite.NEXT_BUTTON_SELECTOR).first();
      const nextButtonVisible = await ItinerarySuite.becomesVisible(nextButton);

      await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.itineraryBuilder, results);

      if (!nextButtonVisible) {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.nextButton
         );
      } else {
         await nextButton.click();

         const choiceBtn = page.locator(ItinerarySuite.REGION_CHOICE_SELECTOR).first();

         if (!(await ItinerarySuite.becomesVisible(choiceBtn))) {
            ItinerarySuite.recordMissingControl(
               results,
               AccessibilityStrings.accessibility.controls.regionChoice
            );
         } else {
            await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.itineraryBuilderStep2, results);
            await choiceBtn.click();
         }
      }

      const finishBtn = page.locator(ItinerarySuite.FINISH_BUTTON_SELECTOR).first();

      if (!(await ItinerarySuite.becomesVisible(finishBtn))) {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.finishButton
         );
      } else {
         await finishBtn.click();
      }

      const noticePopup = page.locator(ItinerarySuite.NOTICE_POPUP_SELECTOR).first();

      results.checks += 1;

      if (!(await ItinerarySuite.becomesVisible(noticePopup))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.scheduleConflictsNoticeDidNotOpen, {
               pageName: ItinerarySuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.scheduleConflictsNotice,
            })
         );
         return;
      }

      await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.scheduleConflictsNotice, results);
      await KeyboardAuditor.assertBackgroundInert(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.scheduleConflictsNotice,
         }),
         results
      );
      await ReflowAndZoomAuditor.checkMobileReflow(
         page,
         ItinerarySuite.PAGE_NAME,
         AccessibilityStrings.accessibility.states.scheduleConflictsNotice,
         results
      );
      await ReflowAndZoomAuditor.restoreDesktopViewport(page);

      await page.keyboard.press('Escape');
      results.checks += 1;

      const confirmPopup = page.locator(ItinerarySuite.CONFIRM_POPUP_SELECTOR).first();

      if (!(await ItinerarySuite.becomesVisible(confirmPopup))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.confirmDialogDidNotOpen, {
               pageName: ItinerarySuite.PAGE_NAME,
               stateName: AccessibilityStrings.accessibility.states.scheduleConflictsConfirmDialog,
            })
         );
         return;
      }

      await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.scheduleConflictsConfirmDialog, results);

      const confirmBtn = page.locator(ItinerarySuite.CONFIRM_DIALOG_BUTTON_SELECTOR).first();

      if (await ItinerarySuite.becomesVisible(confirmBtn)) {
         await confirmBtn.click();
         await page.waitForTimeout(150);
      } else {
         ItinerarySuite.recordMissingControl(
            results,
            AccessibilityStrings.accessibility.controls.confirmDialogButton
         );
      }
   }

   static async isSpeciesOverlayOpen(page) {
      return page.evaluate(overlaySelector => {
         const overlay = globalThis.document.querySelector(overlaySelector);

         if (!overlay) {
            return false;
         }

         const style = globalThis.getComputedStyle(overlay);

         return !overlay.classList.contains('hidden') && style.display !== 'none';
      }, ItinerarySuite.SPECIES_OVERLAY_SELECTOR);
   }

   static async isSpeciesLinkFocused(page) {
      return page.evaluate(selector => {
         const active = globalThis.document.activeElement;

         return Boolean(
            active
            && typeof active.matches === 'function'
            && active.matches(selector)
         );
      }, ItinerarySuite.SPECIES_LINK_SELECTOR);
   }

   static async focusSpeciesLinkWithKeyboard(page) {
      for (let step = 0; step < ItinerarySuite.SPECIES_LINK_TAB_LIMIT; step += 1) {
         if (await ItinerarySuite.isSpeciesLinkFocused(page)) {
            return true;
         }

         await page.keyboard.press('Tab');
      }

      return ItinerarySuite.isSpeciesLinkFocused(page);
   }

   static async checkSpeciesModal(page, results) {
      const speciesLink = page.locator(ItinerarySuite.SPECIES_LINK_SELECTOR).first();

      results.checks += 1;

      if (!(await ItinerarySuite.becomesVisible(speciesLink))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotOpen, {
               pageName: ItinerarySuite.PAGE_NAME,
            })
         );
         return;
      }

      results.checks += 1;

      if (!(await ItinerarySuite.focusSpeciesLinkWithKeyboard(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotOpen, {
               pageName: ItinerarySuite.PAGE_NAME,
            })
         );
         return;
      }

      await KeyboardAuditor.assertVisibleFocus(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesCardButton,
         }),
         results
      );
      await page.keyboard.press('Enter');

      if (!(await ItinerarySuite.waitForSpeciesName(page))) {
         ItinerarySuite.recordSpeciesNameDidNotAppear(results);
         return;
      }

      results.checks += 1;

      await AxeAuditor.audit(
         page,
         ItinerarySuite.PAGE_NAME,
         AccessibilityStrings.accessibility.states.speciesDetailsModal,
         results
      );
      await KeyboardAuditor.assertBackgroundInert(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
         }),
         results
      );
      await KeyboardAuditor.assertFocusInside(
         page,
         ItinerarySuite.SPECIES_OVERLAY_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
         }),
         results
      );
      await KeyboardAuditor.assertVisibleFocus(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
         }),
         results
      );

      await page.keyboard.press('Escape');

      if (!(await ItinerarySuite.waitForSpeciesOverlayClosed(page))) {
         ItinerarySuite.recordSpeciesDetailsDidNotClose(results);
      } else {
         results.checks += 1;
      }

      await KeyboardAuditor.assertFocusMatches(
         page,
         ItinerarySuite.SPECIES_LINK_SELECTOR,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
            pageName: ItinerarySuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
            detail: AccessibilityStrings.accessibility.details.escapeRestoresFocus,
         }),
         results
      );
   }

   static async run(browser, baseUrl) {
      const results = {
         suite: ItinerarySuite.PAGE_NAME,
         checks: 0,
         failures: [],
      };
      const { context, page, flowReady } = await ItinerarySuite.openPage(browser, baseUrl);

      try {
         if (!flowReady) {
            ItinerarySuite.recordMissingFlow(results);
         } else {
            await ItinerarySuite.checkListAndDayPlannerViews(page, results);
            await ItinerarySuite.checkSpeciesModal(page, results);
            await ItinerarySuite.checkBuilderAndConflicts(page, results);

            await ReflowAndZoomAuditor.checkMobileReflow(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.mobile320, results);

            await ReflowAndZoomAuditor.checkZoom200(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, ItinerarySuite.PAGE_NAME, AccessibilityStrings.accessibility.states.zoom200, results);

            await ReflowAndZoomAuditor.restoreDesktopViewport(page);
         }
      } finally {
         await context.close();
      }

      return results;
   }
}
