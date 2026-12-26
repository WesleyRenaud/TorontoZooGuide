import { SearchResultRowBuilder } from './searchResultRowBuilder.js';
import { ResultsStatus } from '../shared/resultsStatus.js';
import { Strings } from '../strings.js';

export class SearchResultsRenderer {
   static renderSearchResults(resultsEl, rows, onFocusRow) {
      if (!Array.isArray(rows) || rows.length === 0) {
         resultsEl.replaceChildren(SearchResultRowBuilder.createTextElement(
            'animal-result-empty',
            Strings.itinerary.emptyText.results
         ));
         ResultsStatus.update(resultsEl, 0);
         return;
      }

      ResultsStatus.update(resultsEl, rows.length);

      resultsEl.replaceChildren(SearchResultRowBuilder.createSearchResultsFragment(rows, onFocusRow));
   }
}
