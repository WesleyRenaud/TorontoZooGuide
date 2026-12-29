import { LikelihoodColors } from '../../scripts/likelihood/likelihoodColors.js';

export class AccessibilityConfig {
   static VIEWPORTS = Object.freeze({
      DESKTOP: Object.freeze({ width: 1280, height: 900 }),
      MOBILE_320: Object.freeze({ width: 320, height: 800 }),
      ZOOM_200: Object.freeze({ width: 640, height: 450 }),
   });

   static WCAG_TAGS = Object.freeze([
      'wcag2a',
      'wcag2aa',
      'wcag21a',
      'wcag21aa',
   ]);

   static PAGE_TIMEOUT_MS = 30000;

   static WHITE = '#ffffff';

   static LIKELIHOOD_COLOR_SET = new Set(
      LikelihoodColors.LIKELIHOOD_COLORS.map(color => color.toLowerCase())
   );

   static CONTRAST_RULES = Object.freeze([
      Object.freeze({
         fgColors: Object.freeze(['#ffffff']),
         bgColors: Object.freeze(['#5e9600', '#5f9800']),
         tokens: Object.freeze([
            'top-bar',
            'nav',
            'aria-current="page"',
            'map.html',
            'animals.html',
            'itinerary.html',
            'itin-panel-view-toggle',
            'itin-panel-edit-btn',
            'itin-btn',
            'itin-add-btn',
            'itin-wizard',
            'itin-step',
            'itinerary-day-module-date',
            'itinerary-day-time-control-label',
            'map-date',
            'species-link',
            'explore-tab',
            'filter-chip',
            '.section:nth-child',
            'console-operations-menu-btn',
         ]),
      }),
      Object.freeze({
         fgColors: Object.freeze(['#ffffff']),
         bgColors: Object.freeze(['#77b800']),
         tokens: Object.freeze([
            'nav',
            'map.html',
            'animals.html',
            'itinerary.html',
            'torontozoo.com',
            'itin-panel-edit-btn',
            'itin-panel-view-toggle',
            'itin-btn',
            'itin-add-btn',
            'itin-wizard',
            'itinerary-day-schedule-item-btn',
            'speciesOverlayTitle',
            'animal-exhibit',
            'console-operations-menu-btn',
            'map-date',
         ]),
      }),
      Object.freeze({
         fgColors: Object.freeze(['#ffffff']),
         bgColors: Object.freeze(['#8bc34a']),
         tokens: Object.freeze([
            'region-button',
            'animal-region',
            'back-button',
            'button:nth-child',
         ]),
      }),
      Object.freeze({
         fgColors: Object.freeze(['#ffffff']),
         bgColors: Object.freeze(['#8fc52e', '#9ccc65', '#aed581', '#bddd98']),
         tokens: Object.freeze([
            'console-operations-menu-btn',
         ]),
      }),
      Object.freeze({
         fgColors: Object.freeze(['#ffffff', '#f0f5e7']),
         bgColors: Object.freeze(['#669b0c', '#7ba92d']),
         tokens: Object.freeze([
            'itin-panel-item',
            'itin-panel-section',
            'itin-panel-',
         ]),
      }),
      Object.freeze({
         fgColors: Object.freeze(['#ebebeb']),
         bgColors: Object.freeze(['#ffffff']),
         tokens: Object.freeze([
            'flatpickr-disabled',
         ]),
      }),
   ]);
}
