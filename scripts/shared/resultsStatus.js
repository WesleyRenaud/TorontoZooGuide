import { Strings } from '../strings.js';
import { FormatString } from '../strings/formatString.js';

export class ResultsStatus {
   static STATUS_SELECTOR = '.results-status';

   static buildText(count) {
      if (count === 0) {
         return Strings.itinerary.selectors.noResultsStatus;
      }

      if (count === 1) {
         return Strings.itinerary.selectors.oneResultStatus;
      }

      return FormatString.formatString(
         Strings.itinerary.selectors.resultsStatus,
         { count }
      );
   }

   static setText(resultsEl, text) {
      const parentEl = resultsEl.parentElement;

      if (!parentEl) {
         return;
      }

      const statusEl = parentEl.querySelector(ResultsStatus.STATUS_SELECTOR);

      if (!statusEl) {
         return;
      }

      if (statusEl.textContent === text) {
         return;
      }

      statusEl.textContent = text;
   }

   static update(resultsEl, count) {
      ResultsStatus.setText(resultsEl, ResultsStatus.buildText(count));
   }

   static clear(resultsEl) {
      ResultsStatus.setText(resultsEl, '');
   }
}
