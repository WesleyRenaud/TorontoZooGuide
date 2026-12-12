import { ScheduleItemResultsBuilder } from './scheduleItemResultsBuilder.js';
import { ResultsStatus } from '../../shared/resultsStatus.js';

export class ScheduleItemResults {
   static renderScheduleItemSearchResults({
      resultsEl,
      rows = [],
      emptyText = '',
      getId,
      getTitle,
      selectedRowId = '',
      renderRowLeft,
      onSelectRow,
   } = {}) {
      if (!resultsEl) {
         return;
      }

      if (!Array.isArray(rows) || rows.length === 0) {
         resultsEl.replaceChildren(ScheduleItemResultsBuilder.createEmptyState(emptyText));
         ResultsStatus.update(resultsEl, 0);
         return;
      }

      ResultsStatus.update(resultsEl, rows.length);

      const fragment = document.createDocumentFragment();

      rows.forEach((row) => {
         fragment.appendChild(
            ScheduleItemResultsBuilder.createResultRow({
               row,
               getId,
               getTitle,
               selectedRowId,
               renderRowLeft,
               onSelectRow,
            })
         );
      });

      resultsEl.replaceChildren(fragment);
   }
}
