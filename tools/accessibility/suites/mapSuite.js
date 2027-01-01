import { AccessibilityConfig } from '../accessibilityConfig.js';
import { AccessibilityMotionDisabler } from '../accessibilityMotionDisabler.js';
import { AccessibilityServer } from '../accessibilityServer.js';
import { AxeAuditor } from '../axeAuditor.js';
import { KeyboardAuditor } from '../keyboardAuditor.js';
import { MapFitAuditor } from '../mapFitAuditor.js';
import { devices } from 'playwright';
import { ReflowAndZoomAuditor } from '../reflowAndZoomAuditor.js';
import { MarkerTypeRendererFactory } from '../../../scripts/markers/markerTypeRendererFactory.js';
import { ScheduleItemKind } from '../../../scripts/shared/enums/scheduleItemKind.js';
import { Strings } from '../../../scripts/strings.js';
import { AccessibilityStrings } from '../../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../../scripts/strings/formatString.js';

export class MapSuite {
   static PAGE_NAME = 'map.html';

   static MARKER_SELECTOR = '.marker';

   static TOOLTIP_SELECTOR = '#tooltip';

   static DATE_INPUT_SELECTOR = '#mapDate';

   static SEARCH_INPUT_SELECTOR = '#animalSearch';

   static SEARCH_RESULT_ROW_SELECTOR = '#animalSearchResults .animal-result';

   static OFF_DISPLAY_TOGGLE_SELECTOR = '#includeOffDisplayAnimals';

   static SEARCH_PREFIX_LENGTH = 2;

   static TOOLTIP_DETAIL_TRIGGER_SELECTOR = '#tooltip .species-link, #tooltip a[href], #tooltip button';

   static SPECIES_OVERLAY_SELECTOR = '#speciesOverlay';

   static OPEN_CALENDAR_SELECTOR = '.flatpickr-calendar.open';

   static async openPage(browser, baseUrl) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
      });

      await AccessibilityMotionDisabler.disableMotion(context);
      const page = await context.newPage();

      page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
      await AccessibilityServer.installWriteGuard(page);
      await page.goto(`${baseUrl}/map.html`, { waitUntil: 'load' });

      return {
         context,
         page,
         markerAttached: await MapSuite.waitForMarker(page),
      };
   }

   static async waitForMarker(page) {
      return page.waitForSelector(MapSuite.MARKER_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingMarker(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.markerDidNotAppear, {
            pageName: MapSuite.PAGE_NAME,
         })
      );
   }

   static async isTooltipOpen(page) {
      return page.evaluate(tooltipSelector => {
         const tooltip = globalThis.document.querySelector(tooltipSelector);

         if (!tooltip) {
            return false;
         }

         const style = globalThis.getComputedStyle(tooltip);

         return !tooltip.hidden && style.display !== 'none';
      }, MapSuite.TOOLTIP_SELECTOR);
   }

   static async waitForTooltipOpen(page) {
      return page.waitForFunction(tooltipSelector => {
         const tooltip = globalThis.document.querySelector(tooltipSelector);

         if (!tooltip) {
            return false;
         }

         return globalThis.getComputedStyle(tooltip).display !== 'none';
      }, MapSuite.TOOLTIP_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForSearchResults(page) {
      return page.waitForSelector(MapSuite.SEARCH_RESULT_ROW_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static async waitForDatePickerOpen(page) {
      return page.waitForSelector(MapSuite.OPEN_CALENDAR_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForSpeciesOverlayOpen(page) {
      return page.waitForFunction(overlaySelector => {
         const overlay = globalThis.document.querySelector(overlaySelector);

         if (!overlay) {
            return false;
         }

         const style = globalThis.getComputedStyle(overlay);

         return !overlay.classList.contains('hidden') && style.display !== 'none';
      }, MapSuite.SPECIES_OVERLAY_SELECTOR, {
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForOffDisplayToggle(page) {
      return page.locator(MapSuite.OFF_DISPLAY_TOGGLE_SELECTOR).waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForDateInput(page) {
      return page.locator(MapSuite.DATE_INPUT_SELECTOR).waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForSearchInput(page) {
      return page.locator(MapSuite.SEARCH_INPUT_SELECTOR).waitFor({
         state: 'visible',
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static async waitForMobileDateReadout(page) {
      return page.locator('.map-date-field.has-readout').waitFor({
         timeout: AccessibilityConfig.STEP_WAIT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingMobileDateReadout(results) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.mobileDateReadoutDidNotAppear, {
            pageName: MapSuite.PAGE_NAME,
         })
      );
   }

   static async checkPinPopupFlows(page, results) {
      const pinHandles = await page.evaluate(markerSelector => {
         const markers = Array.from(globalThis.document.querySelectorAll(markerSelector));
         let singleIdx = -1;
         let multiIdx = -1;

         markers.forEach((marker, idx) => {
            const text = String(marker.textContent).trim();

            if (multiIdx === -1 && /^\d+$/.test(text) && Number(text) > 1) {
               multiIdx = idx;
            } else if (singleIdx === -1 && !/^\d+$/.test(text)) {
               singleIdx = idx;
            }
         });

         return { singleIdx, multiIdx };
      }, MapSuite.MARKER_SELECTOR);

      const pinsToTest = [];

      results.checks += 1;

      if (pinHandles.singleIdx < 0) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.singleSpeciesMarkerDidNotAppear, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
      } else {
         pinsToTest.push({ label: AccessibilityStrings.accessibility.states.singleSpeciesPinPopup, index: pinHandles.singleIdx });
      }

      results.checks += 1;

      if (pinHandles.multiIdx < 0) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.multiSpeciesMarkerDidNotAppear, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
      } else {
         pinsToTest.push({ label: AccessibilityStrings.accessibility.states.multiSpeciesPinPopup, index: pinHandles.multiIdx });
      }

      for (const pin of pinsToTest) {
         const marker = page.locator(MapSuite.MARKER_SELECTOR).nth(pin.index);

         await marker.focus();
         await page.keyboard.press('Enter');
         results.checks += 1;

         if (!(await MapSuite.waitForTooltipOpen(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.pinPopupDidNotOpen, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: pin.label,
               })
            );
            continue;
         }

         await page.waitForTimeout(100);

         await KeyboardAuditor.assertFocusInside(
            page,
            MapSuite.TOOLTIP_SELECTOR,
            FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
               pageName: MapSuite.PAGE_NAME,
               stateName: pin.label,
               detail: AccessibilityStrings.accessibility.details.enterFocus,
            }),
            results
         );
         await KeyboardAuditor.assertVisibleFocus(
            page,
            FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
               pageName: MapSuite.PAGE_NAME,
               stateName: pin.label,
               detail: AccessibilityStrings.accessibility.details.activeControl,
            }),
            results
         );
         await AxeAuditor.audit(page, MapSuite.PAGE_NAME, pin.label, results);

         await page.keyboard.press('Shift+Tab');
         await page.waitForTimeout(100);
         await KeyboardAuditor.assertFocusMatches(
            page,
            MapSuite.MARKER_SELECTOR,
            FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
               pageName: MapSuite.PAGE_NAME,
               stateName: pin.label,
               detail: AccessibilityStrings.accessibility.details.shiftTabReturnsToPin,
            }),
            results
         );

         if (await MapSuite.isTooltipOpen(page)) {
            await page.keyboard.press('Escape');
            await page.waitForTimeout(100);
         }

         await marker.focus();
         await page.keyboard.press('Enter');
         results.checks += 1;

         if (!(await MapSuite.waitForTooltipOpen(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.pinPopupDidNotOpen, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: pin.label,
               })
            );
            continue;
         }

         await page.keyboard.press('Escape');
         await page.waitForTimeout(100);
         await KeyboardAuditor.assertFocusMatches(
            page,
            MapSuite.MARKER_SELECTOR,
            FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
               pageName: MapSuite.PAGE_NAME,
               stateName: pin.label,
               detail: AccessibilityStrings.accessibility.details.escapeRestoresPinFocus,
            }),
            results
         );

         await marker.focus();
         await page.keyboard.press('Enter');
         results.checks += 1;

         if (!(await MapSuite.waitForTooltipOpen(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.pinPopupDidNotOpen, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: pin.label,
               })
            );
            continue;
         }

         const focusableCount = await page.evaluate(tooltipSelector => {
            const tooltip = globalThis.document.querySelector(tooltipSelector);

            if (!tooltip) {
               return 0;
            }

            return tooltip.querySelectorAll('a[href], button:not([disabled]), [tabindex="0"]').length;
         }, MapSuite.TOOLTIP_SELECTOR);

         for (let step = 0; step < focusableCount + 1; step += 1) {
            await page.keyboard.press('Tab');
         }

         await page.waitForTimeout(150);
         results.checks += 1;

         if (await MapSuite.isTooltipOpen(page)) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.tabDidNotClosePopup, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: pin.label,
               })
            );
         }
      }
   }

   static async markCurrentMarkers(page) {
      await page.evaluate(markerSelector => {
         globalThis.document.querySelectorAll(markerSelector).forEach(marker => {
            marker.renderedBeforeOffDisplayRefresh = true;
         });
      }, MapSuite.MARKER_SELECTOR);
   }

   static async waitForMarkersToBeReplaced(page) {
      return page.waitForFunction(markerSelector => {
         const markers = Array.from(globalThis.document.querySelectorAll(markerSelector));

         return markers.length > 0
            && markers.every(marker => !marker.renderedBeforeOffDisplayRefresh);
      }, MapSuite.MARKER_SELECTOR, {
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static async checkOffDisplayPopup(page, results) {
      const offDisplayToggle = page.locator(MapSuite.OFF_DISPLAY_TOGGLE_SELECTOR);

      results.checks += 1;

      if (!(await MapSuite.waitForOffDisplayToggle(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: MapSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.offDisplayToggle,
            })
         );
         return;
      }

      if (!(await offDisplayToggle.isChecked())) {
         await MapSuite.markCurrentMarkers(page);
         await offDisplayToggle.check();
         results.checks += 1;

         if (!(await MapSuite.waitForMarkersToBeReplaced(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.markersDidNotRefresh, {
                  pageName: MapSuite.PAGE_NAME,
               })
            );
            return;
         }
      }

      const offDisplayMarkerIdx = await page.evaluate(({ markerSelector, offDisplayIconToken }) => {
         const markers = Array.from(globalThis.document.querySelectorAll(markerSelector));

         return markers.findIndex(marker => {
            return String(marker.style.backgroundImage).includes(`-${offDisplayIconToken}.`);
         });
      }, {
         markerSelector: MapSuite.MARKER_SELECTOR,
         offDisplayIconToken: MarkerTypeRendererFactory.OFF_DISPLAY_FOR_SEASON_VISUAL.iconToken,
      });

      results.checks += 1;

      if (offDisplayMarkerIdx < 0) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.offDisplayMarkerDidNotAppear, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
      } else {
         const marker = page.locator(MapSuite.MARKER_SELECTOR).nth(offDisplayMarkerIdx);

         await marker.focus();
         await page.keyboard.press('Enter');
         results.checks += 1;

         if (!(await MapSuite.waitForTooltipOpen(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.pinPopupDidNotOpen, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.offDisplayPinPopup,
               })
            );
         } else {
            await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.offDisplayPinPopup, results);
         }
         await page.keyboard.press('Escape');
         await page.waitForTimeout(100);
      }

      await offDisplayToggle.uncheck();
      await page.waitForTimeout(200);
   }

   static async checkSpeciesModal(page, results) {
      const marker = page.locator(MapSuite.MARKER_SELECTOR).first();

      await marker.focus();
      await page.keyboard.press('Enter');
      results.checks += 1;

      if (!(await MapSuite.waitForTooltipOpen(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotOpen, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
         return;
      }

      const detailTrigger = page.locator(MapSuite.TOOLTIP_DETAIL_TRIGGER_SELECTOR).first();

      if (await detailTrigger.count() === 0) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotOpen, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
         await page.keyboard.press('Escape');
         return;
      }

      await detailTrigger.click();

      if (!(await MapSuite.waitForSpeciesOverlayOpen(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.speciesDetailsDidNotOpen, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
         await page.keyboard.press('Escape');
         return;
      }

      await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.speciesDetailsModal, results);
      await KeyboardAuditor.assertBackgroundInert(
         page,
         FormatString.formatString(AccessibilityStrings.accessibility.messages.context, {
            pageName: MapSuite.PAGE_NAME,
            stateName: AccessibilityStrings.accessibility.states.speciesDetailsModal,
         }),
         results
      );
      await page.keyboard.press('Escape');
      await page.waitForTimeout(150);
   }

   static async checkDatePickerAndSearch(page, results) {
      const dateInput = page.locator(MapSuite.DATE_INPUT_SELECTOR);

      results.checks += 1;

      if (!(await MapSuite.waitForDateInput(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: MapSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.dateInput,
            })
         );
      } else {
         await dateInput.focus();
         await page.keyboard.press('Enter');
         results.checks += 1;

         if (!(await MapSuite.waitForDatePickerOpen(page))) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.datePickerDidNotOpen, {
                  pageName: MapSuite.PAGE_NAME,
               })
            );
         } else {
            await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.datePickerOpen, results);
            await page.keyboard.press('Escape');
            await page.waitForTimeout(150);
            await KeyboardAuditor.assertFocusMatches(
               page,
               MapSuite.DATE_INPUT_SELECTOR,
               FormatString.formatString(AccessibilityStrings.accessibility.messages.contextDetail, {
                  pageName: MapSuite.PAGE_NAME,
                  stateName: AccessibilityStrings.accessibility.states.datePicker,
                  detail: AccessibilityStrings.accessibility.details.escapeRestoresFocus,
               }),
               results
            );
         }
      }

      const searchInput = page.locator(MapSuite.SEARCH_INPUT_SELECTOR);

      results.checks += 1;

      if (!(await MapSuite.waitForSearchInput(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.controlDidNotBecomeVisible, {
               pageName: MapSuite.PAGE_NAME,
               controlName: AccessibilityStrings.accessibility.controls.searchInput,
            })
         );
         return;
      }

      const searchTerm = await MapSuite.getSearchTermFromMarker(page);

      results.checks += 1;

      if (!searchTerm) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.singleSpeciesMarkerDidNotAppear, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
         return;
      }

      await searchInput.fill(searchTerm);
      results.checks += 1;

      if (!(await MapSuite.waitForSearchResults(page))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.searchResultsDidNotAppear, {
               pageName: MapSuite.PAGE_NAME,
            })
         );
      } else {
         await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.searchResults, results);
      }

      await searchInput.fill('');
      await page.waitForTimeout(150);
   }

   static async getSearchTermFromMarker(page) {
      const markerLabel = await page.evaluate(markerSelector => {
         const markers = Array.from(globalThis.document.querySelectorAll(markerSelector));
         const singleMarker = markers.find(marker => !/^\d+$/.test(String(marker.textContent).trim()));

         if (!singleMarker) {
            return '';
         }

         return String(singleMarker.getAttribute('aria-label')).trim();
      }, MapSuite.MARKER_SELECTOR);

      return markerLabel.slice(0, MapSuite.SEARCH_PREFIX_LENGTH);
   }

   static async checkMobileDateInput(browser, baseUrl, results) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.MOBILE_320,
         isMobile: true,
         hasTouch: true,
         userAgent: devices['iPhone 13'].userAgent,
      });
      const messages = AccessibilityStrings.accessibility.messages;
      const check = (passed, message, values = {}) => {
         results.checks += 1;

         if (!passed) {
            results.failures.push(FormatString.formatString(message, {
               pageName: MapSuite.PAGE_NAME,
               ...values,
            }));
         }
      };

      try {
         await AccessibilityMotionDisabler.disableMotion(context);
         const page = await context.newPage();
         page.setDefaultTimeout(AccessibilityConfig.STEP_WAIT_MS);
         await AccessibilityServer.installWriteGuard(page);
         await page.goto(baseUrl + '/' + MapSuite.PAGE_NAME, { waitUntil: 'load' });

         if (!(await MapSuite.waitForMobileDateReadout(page))) {
            MapSuite.recordMissingMobileDateReadout(results);
            return;
         }

         const input = page.locator('#mapDateField .flatpickr-mobile');
         const native = await input.count() > 0 && await input.getAttribute('type') === 'date';

         const overlay = await page.evaluate(() => {
            const field = globalThis.document.getElementById('mapDateField');
            const mobile = field.querySelector('.flatpickr-mobile');
            const readout = field.querySelector('.map-date-readout');

            if (!mobile) {
               return { covered: false, labelled: false };
            }

            const a = mobile.getBoundingClientRect();
            const b = readout.getBoundingClientRect();
            const style = globalThis.getComputedStyle(mobile);
            const hit = globalThis.document.elementFromPoint(
               b.left + b.width / 2,
               b.top + b.height / 2
            );

            return {
               covered: style.position === 'absolute'
                  && Number(style.opacity) === 0
                  && a.left === b.left
                  && a.top === b.top
                  && a.right === b.right
                  && a.bottom === b.bottom
                  && hit === mobile,
               labelled: mobile.getAttribute('aria-labelledby') === 'mapDateLabel mapDateReadoutWhen',
            };
         });

         check(native && overlay.covered, messages.mobileDateInputOverlay);

         if (!native) {
            return;
         }

         check(overlay.labelled, messages.mobileDateInputLabel);

         await page.keyboard.press('Shift');
         await input.focus();
         const focused = await page.locator('#mapDateField').evaluate(field => (
            globalThis.getComputedStyle(field).outlineStyle !== 'none'
         ));

         await input.blur();
         await input.tap();
         const pointerSuppressed = await page.locator('#mapDateField').evaluate(field => (
            globalThis.getComputedStyle(field).outlineStyle === 'none'
         ));
         check(focused && pointerSuppressed, messages.mobileDateInputFocus);
         await input.blur();

         for (const preset of [Strings.map.presetIds.winter, Strings.map.presetIds.summer]) {
            await page.selectOption('#mapPreset', preset);
            await page.waitForFunction(() => globalThis.document.getElementById('mapDate').disabled);
            check(!(await input.isVisible()), messages.mobileDateInputHidden, { preset });
         }

         await page.selectOption('#mapPreset', Strings.map.presetIds.specificDay);
         await input.waitFor({ state: 'visible' });
      } finally {
         await context.close();
      }
   }

   static async checkSearchResultHeights(browser, baseUrl, results) {
      const context = await browser.newContext({
         viewport: AccessibilityConfig.VIEWPORTS.DESKTOP,
         serviceWorkers: 'block',
      });

      try {
         await AccessibilityMotionDisabler.disableMotion(context);
         const page = await context.newPage();
         page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
         await AccessibilityServer.installWriteGuard(page, {
            '/search': async () => ({
               status: 200,
               body: {
                  [ScheduleItemKind.ANIMAL.itemType]: [
                     { species: 'Fixture Lion', exhibit: 'Fixture Savanna' },
                     { species: 'Fixture Animal', exhibit: '' },
                  ],
                  restrooms: [{ title: 'Fixture Restroom' }],
               },
            }),
         });
         await page.route('**/fixture-savanna/fixture-lion.png', route => route.fulfill({
            contentType: 'image/svg+xml',
            body: '<svg xmlns="http://www.w3.org/2000/svg" width="45" height="35"/>',
         }));
         await page.goto(baseUrl + '/' + MapSuite.PAGE_NAME, { waitUntil: 'load' });
         await MapSuite.waitForMarker(page);
         await page.locator(MapSuite.SEARCH_INPUT_SELECTOR).fill('Fixture');
         await page.waitForFunction(selector => (
            globalThis.document.querySelectorAll(selector).length === 3
         ), MapSuite.SEARCH_RESULT_ROW_SELECTOR);

         for (const viewport of [AccessibilityConfig.VIEWPORTS.DESKTOP, AccessibilityConfig.VIEWPORTS.MOBILE_320]) {
            await page.setViewportSize(viewport);

            if (!(await page.locator(MapSuite.SEARCH_INPUT_SELECTOR).isVisible())) {
               await page.locator('#exploreMenuToggle').click();
            }

            const measured = await page.evaluate(async selector => {
               await globalThis.document.fonts.ready;
               const rows = Array.from(globalThis.document.querySelectorAll(selector));
               const images = rows.flatMap(row => Array.from(row.querySelectorAll('img')));
               await Promise.all(images.map(image => {
                  image.loading = 'eager';
                  return image.decode();
               }));

               return {
                  loadedPhotos: images.filter(image => image.naturalWidth > 0).length,
                  heights: rows.map(row => row.getBoundingClientRect().height / row.currentCSSZoom),
               };
            }, MapSuite.SEARCH_RESULT_ROW_SELECTOR);

            results.checks += 1;
            const photoHeight = measured.heights[0];

            if (
               measured.heights.length !== 3
               || measured.loadedPhotos !== 1
               || measured.heights.some(height => height <= 0 || Math.abs(height - photoHeight) > 0.5)
            ) {
               results.failures.push(FormatString.formatString(
                  AccessibilityStrings.accessibility.messages.searchResultHeightsDiffer,
                  {
                     pageName: MapSuite.PAGE_NAME,
                     width: viewport.width,
                     heights: measured.heights.join(', '),
                  }
               ));
            }
         }
      } finally {
         await context.close();
      }
   }

   static async run(browser, baseUrl) {
      const results = {
         suite: MapSuite.PAGE_NAME,
         checks: 0,
         failures: [],
      };
      const { context, page, markerAttached } = await MapSuite.openPage(browser, baseUrl);

      try {
         if (!markerAttached) {
            MapSuite.recordMissingMarker(results);
         } else {
            await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultLoad, results);
            await MapSuite.checkPinPopupFlows(page, results);
            await MapSuite.checkOffDisplayPopup(page, results);
            await MapSuite.checkSpeciesModal(page, results);
            await MapSuite.checkDatePickerAndSearch(page, results);

            await ReflowAndZoomAuditor.checkMobileReflow(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.mobile320, results);

            await ReflowAndZoomAuditor.checkZoom200(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.defaultState, results);
            await AxeAuditor.audit(page, MapSuite.PAGE_NAME, AccessibilityStrings.accessibility.states.zoom200, results);

            await ReflowAndZoomAuditor.restoreDesktopViewport(page);
         }
      } finally {
         await context.close();
      }

      await MapFitAuditor.checkDefaultView(browser, baseUrl, results);
      await MapSuite.checkMobileDateInput(browser, baseUrl, results);
      await MapSuite.checkSearchResultHeights(browser, baseUrl, results);

      return results;
   }
}
