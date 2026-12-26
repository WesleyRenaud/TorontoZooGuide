import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

export class AccessibilityExternalAssets {
   static NODE_MODULES_DIR = path.resolve(process.cwd(), 'node_modules');

   static JAVASCRIPT = 'application/javascript; charset=utf-8';

   static CSS = 'text/css; charset=utf-8';

   static JSON = 'application/json';

   static WEATHER_HOST = 'api.openweathermap.org';

   static FONT_STYLESHEET_HOST = 'fonts.googleapis.com';

   static FONT_FILE_HOST = 'fonts.gstatic.com';

   static FILES_BY_URL = new Map([
      ['https://code.jquery.com/jquery-3.7.1.min.js', ['jquery/dist/jquery.min.js', AccessibilityExternalAssets.JAVASCRIPT]],
      ['https://cdn.jsdelivr.net/npm/flatpickr', ['flatpickr/dist/flatpickr.min.js', AccessibilityExternalAssets.JAVASCRIPT]],
      ['https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css', ['flatpickr/dist/flatpickr.min.css', AccessibilityExternalAssets.CSS]],
      ['https://cdn.jsdelivr.net/npm/@panzoom/panzoom/dist/panzoom.min.js', ['@panzoom/panzoom/dist/panzoom.min.js', AccessibilityExternalAssets.JAVASCRIPT]],
   ]);

   static EMPTY_WEATHER = Object.freeze({
      main: { temp: 0, temp_max: 0 },
      city: { timezone: 0 },
      list: [],
   });

   static async fulfillFromLocalCopy(route, url) {
      if (url.hostname === AccessibilityExternalAssets.WEATHER_HOST) {
         await route.fulfill({
            status: 200,
            contentType: AccessibilityExternalAssets.JSON,
            body: JSON.stringify(AccessibilityExternalAssets.EMPTY_WEATHER),
         });
         return true;
      }

      if (url.hostname === AccessibilityExternalAssets.FONT_STYLESHEET_HOST) {
         await route.fulfill({
            status: 200,
            contentType: AccessibilityExternalAssets.CSS,
            body: '',
         });
         return true;
      }

      if (url.hostname === AccessibilityExternalAssets.FONT_FILE_HOST) {
         await route.fulfill({
            status: 200,
            body: '',
         });
         return true;
      }

      const asset = AccessibilityExternalAssets.FILES_BY_URL.get(url.href);

      if (!asset) {
         return false;
      }

      await route.fulfill({
         status: 200,
         contentType: asset[1],
         body: fs.readFileSync(path.join(AccessibilityExternalAssets.NODE_MODULES_DIR, asset[0])),
      });
      return true;
   }
}
