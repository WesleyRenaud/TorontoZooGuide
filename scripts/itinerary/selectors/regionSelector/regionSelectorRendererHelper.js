import { DisclosureBinder } from '../../../shared/disclosureBinder.js';

export class RegionSelectorRendererHelper {
   static CHOICE_ROW_SELECTOR = '.itin-region-choice-row';

   static createEmptyState(message) {
      const emptyEl = document.createElement('div');
      emptyEl.className = 'itin-empty';
      emptyEl.textContent = message;
      return emptyEl;
   }

   static getFocusedChoiceRow(resultsEl) {
      if (!DisclosureBinder.isFocusWithin(resultsEl)) {
         return null;
      }

      return globalThis.document.activeElement.closest(
         RegionSelectorRendererHelper.CHOICE_ROW_SELECTOR
      );
   }

   static isSameChoiceRow(left, right) {
      if (left.dataset.action !== right.dataset.action) {
         return false;
      }

      if (left.dataset.region !== right.dataset.region) {
         return false;
      }

      return left.dataset.exhibit === right.dataset.exhibit;
   }

   static findMatchingChoiceRow(resultsEl, sourceRow) {
      const rows = resultsEl.querySelectorAll(
         RegionSelectorRendererHelper.CHOICE_ROW_SELECTOR
      );

      for (const row of rows) {
         if (RegionSelectorRendererHelper.isSameChoiceRow(row, sourceRow)) {
            return row;
         }
      }

      return null;
   }

   static restoreFocusedChoiceRow(resultsEl, focusedRow) {
      if (!focusedRow) {
         return;
      }

      const nextRow = RegionSelectorRendererHelper.findMatchingChoiceRow(
         resultsEl,
         focusedRow
      );

      if (!nextRow) {
         return;
      }

      DisclosureBinder.restoreFocus(nextRow);
   }
}
