import { Strings } from '../../../strings.js';

export class AnimalSpeciesResultsView {
   static createAnimalSpeciesResultsView({ inputEl, resultsEl } = {}) {
      let currentMatches = [];
      let highlightedIndex = -1;

      function renderResults(children = []) {
         resultsEl.replaceChildren(...children);
      }

      function setExpanded(isExpanded) {
         inputEl.setAttribute('aria-expanded', String(isExpanded));
      }

      function clear() {
         renderResults();
         resultsEl.classList.remove('active');
         setExpanded(false);
         inputEl.removeAttribute('aria-activedescendant');
         currentMatches = [];
         highlightedIndex = -1;
      }

      function updateHighlight() {
         const items = resultsEl.querySelectorAll('.console-operations-autocomplete-item');

         inputEl.removeAttribute('aria-activedescendant');

         items.forEach((item, index) => {
            const isHighlighted = index === highlightedIndex;

            item.classList.toggle('is-highlighted', isHighlighted);
            item.setAttribute('aria-selected', String(isHighlighted));

            if (isHighlighted) {
               inputEl.setAttribute('aria-activedescendant', item.id);
               item.scrollIntoView({ block: 'nearest' });
            }
         });
      }

      function selectSpecies(species) {
         inputEl.value = species;
         clear();
         inputEl.dispatchEvent(new Event('change', { bubbles: true }));
      }

      function render(matches) {
         currentMatches = matches;
         highlightedIndex = -1;

         if (!matches.length) {
            const empty = document.createElement('div');
            empty.className = 'console-operations-autocomplete-empty';
            empty.setAttribute('role', 'option');
            empty.textContent = Strings.common.noMatches;
            renderResults([empty]);
            resultsEl.classList.add('active');
            setExpanded(true);
            inputEl.removeAttribute('aria-activedescendant');
            return;
         }

         const fragment = document.createDocumentFragment();

         matches.forEach((species, index) => {
            const item = document.createElement('button');
            item.type = 'button';
            item.className = 'console-operations-autocomplete-item';
            item.textContent = species;
            item.id = `${resultsEl.id}-option-${index}`;
            item.tabIndex = -1;
            item.setAttribute('role', 'option');
            item.setAttribute('aria-selected', 'false');

            item.addEventListener('mousedown', (event) => {
               event.preventDefault();
            });

            item.addEventListener('click', () => {
               selectSpecies(species);
            });

            fragment.appendChild(item);
         });

         renderResults([fragment]);
         resultsEl.classList.add('active');
         setExpanded(true);
         inputEl.removeAttribute('aria-activedescendant');
      }

      function handleKeydown(event) {
         const hasResults =
            resultsEl.classList.contains('active') &&
            currentMatches.length > 0;

         if (event.key === 'Escape') {
            clear();
            return;
         }

         if (!hasResults) {
            return;
         }

         if (event.key === 'ArrowDown') {
            event.preventDefault();
            highlightedIndex = Math.min(highlightedIndex + 1, currentMatches.length - 1);
            updateHighlight();
            return;
         }

         if (event.key === 'ArrowUp') {
            event.preventDefault();
            highlightedIndex = Math.max(highlightedIndex - 1, 0);
            updateHighlight();
            return;
         }

         if (event.key === 'Enter') {
            if (highlightedIndex >= 0 && highlightedIndex < currentMatches.length) {
               event.preventDefault();
               selectSpecies(currentMatches[highlightedIndex]);
            }
         }
      }

      return {
         clear,
         render,
         handleKeydown,
      };
   }
}
