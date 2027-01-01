import { AccessibilityConfig } from './accessibilityConfig.js';
import { AccessibilityMotionDisabler } from './accessibilityMotionDisabler.js';
import { AccessibilityServer } from './accessibilityServer.js';
import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class MapFitAuditor {
   static PAGE_NAME = 'map.html';

   static SELECTORS = Object.freeze({
      container: '#mapInner',
      stage: '#mapStage',
      marker: '#mapInner .marker',
      anyMarker: '.marker',
   });

   static DEVICE_SCALE_FACTOR = 2;

   static MAX_COVER_SLACK_PX = 2;

   static GAP_TOLERANCE_PX = 0.5;

   static DRAG_DISTANCE_PX = 100;

   static DRAG_STEPS = 5;

   static DRAG_DIRECTIONS = Object.freeze([-1, 1]);

   static async measure(page) {
      return page.evaluate(selectors => new Promise(resolve => {
         globalThis.requestAnimationFrame(() => globalThis.requestAnimationFrame(() => {
            const container = globalThis.document.querySelector(selectors.container);
            const stage = globalThis.document.querySelector(selectors.stage);
            const outer = container.getBoundingClientRect();
            const inner = stage.getBoundingClientRect();
            const zoom = container.currentCSSZoom;

            resolve({
               x: (inner.left - outer.left) / zoom,
               y: (inner.top - outer.top) / zoom,
               edges: [
                  (outer.left - inner.left) / zoom,
                  (outer.top - inner.top) / zoom,
                  (inner.right - outer.right) / zoom,
                  (inner.bottom - outer.bottom) / zoom,
               ],
               stageWidth: Number((inner.width / zoom).toFixed(2)),
               stageHeight: Number((inner.height / zoom).toFixed(2)),
               containerWidth: Number((outer.width / zoom).toFixed(2)),
               containerHeight: Number((outer.height / zoom).toFixed(2)),
            });
         }));
      }), MapFitAuditor.SELECTORS);
   }

   static async drag(page, direction) {
      const point = await page.evaluate(selectors => {
         const container = globalThis.document.querySelector(selectors.container);
         const rect = container.getBoundingClientRect();
         const x = rect.left + (rect.width / 2);

         for (let offset = 0; offset < rect.height / 3; offset += 10) {
            const y = rect.top + (rect.height / 2) + offset;
            const target = globalThis.document.elementFromPoint(x, y);

            if (container.contains(target) && !target.closest(selectors.anyMarker)) {
               return { x, y };
            }
         }

         return null;
      }, MapFitAuditor.SELECTORS);

      await page.mouse.move(point.x, point.y);
      await page.mouse.down();
      await page.mouse.move(
         point.x + (direction * MapFitAuditor.DRAG_DISTANCE_PX),
         point.y + (direction * MapFitAuditor.DRAG_DISTANCE_PX),
         { steps: MapFitAuditor.DRAG_STEPS }
      );
      await page.mouse.up();
   }

   static async checkViewport(page, viewport, results) {
      const view = { pageName: MapFitAuditor.PAGE_NAME, width: viewport.width, height: viewport.height };
      const before = await MapFitAuditor.measure(page);

      results.checks += 1;

      if (before.edges.some(edge => (
         edge < -MapFitAuditor.GAP_TOLERANCE_PX || edge > MapFitAuditor.MAX_COVER_SLACK_PX
      ))) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.mapStageDoesNotFit, {
               ...view,
               stageWidth: before.stageWidth,
               stageHeight: before.stageHeight,
               containerWidth: before.containerWidth,
               containerHeight: before.containerHeight,
            })
         );
      }

      for (const direction of MapFitAuditor.DRAG_DIRECTIONS) {
         await MapFitAuditor.drag(page, direction);
         const after = await MapFitAuditor.measure(page);

         results.checks += 1;

         if (after.x !== before.x || after.y !== before.y) {
            results.failures.push(
               FormatString.formatString(AccessibilityStrings.accessibility.messages.mapMovedOnDrag, {
                  ...view,
                  x: Number((after.x - before.x).toFixed(2)),
                  y: Number((after.y - before.y).toFixed(2)),
               })
            );
            return;
         }
      }
   }

   static async waitForMarker(page) {
      return page.waitForSelector(MapFitAuditor.SELECTORS.marker, {
         state: 'attached',
         timeout: AccessibilityConfig.PAGE_TIMEOUT_MS,
      }).then(() => true, () => false);
   }

   static recordMissingMarker(results, viewport) {
      results.checks += 1;
      results.failures.push(
         FormatString.formatString(AccessibilityStrings.accessibility.messages.mapMarkerDidNotAppear, {
            pageName: MapFitAuditor.PAGE_NAME,
            width: viewport.width,
            height: viewport.height,
         })
      );
   }

   static async checkDefaultView(browser, baseUrl, results) {
      for (const viewport of Object.values(AccessibilityConfig.MAP_FIT_VIEWPORTS)) {
         const context = await browser.newContext({
            viewport,
            deviceScaleFactor: MapFitAuditor.DEVICE_SCALE_FACTOR,
         });

         try {
            await AccessibilityMotionDisabler.disableMotion(context);
            const page = await context.newPage();

            page.setDefaultTimeout(AccessibilityConfig.PAGE_TIMEOUT_MS);
            await AccessibilityServer.installWriteGuard(page);
            await page.goto(`${baseUrl}/${MapFitAuditor.PAGE_NAME}`, { waitUntil: 'load' });

            if (!(await MapFitAuditor.waitForMarker(page))) {
               MapFitAuditor.recordMissingMarker(results, viewport);
               continue;
            }

            await MapFitAuditor.checkViewport(page, viewport, results);
         } finally {
            await context.close();
         }
      }
   }
}
