import { ValueNormalizer } from '../api/valueNormalizer.js';
import { ExploreFilter } from './exploreFilter.js';
import { DisclosureBinder } from '../shared/disclosureBinder.js';
import { ItemType } from '../shared/enums/itemType.js';
import { RevealScroller } from '../shared/revealScroller.js';
import { Strings } from '../strings.js';

export class ExploreFilterBinder {
   static TRANSPORTATION_ROUTE_SELECTOR = 'input[name="transportationRoute-zoomobile"]:checked';

   static DEFAULT_SELECTED_TYPES = [ItemType.ANIMAL];

   static OPEN_CLASS = 'open';

   static getSelectedTransportationRoute() {
      const checked = document.querySelector(ExploreFilterBinder.TRANSPORTATION_ROUTE_SELECTOR);
      return checked?.value ?? 'none';
   }

   static hasTransportationRoute(transportationRoute) {
      return transportationRoute !== 'none';
   }

   static createFallbackExploreFilter() {
      return {
         getSelectedTypes: () => [...ExploreFilterBinder.DEFAULT_SELECTED_TYPES],
         buildSearchIncludeFlags: () => ExploreFilter.buildExploreSearchIncludeFlags(
            ExploreFilterBinder.DEFAULT_SELECTED_TYPES,
            'none'
         ),
      };
   }

   static getFilterRefs(multiSelect) {
      const dropdown = multiSelect.querySelector('.multi-select-dropdown');

      return {
         button: multiSelect.querySelector('.multi-select-button'),
         dropdown,
         checkboxes: Array.from(dropdown?.querySelectorAll('input[type="checkbox"]') ?? []),
         chipContainer: multiSelect.querySelector('.selected-values'),
      };
   }

   static getCheckboxLabel(checkbox) {
      return ValueNormalizer.asTrimmedString(checkbox.closest('label')?.textContent)
         || checkbox.value;
   }

   static createNoSelectionChip() {
      const chip = document.createElement('span');
      chip.className = 'filter-none';
      chip.textContent = Strings.map.transportationRoute.none;
      return chip;
   }

   static createFilterChip(label) {
      const chip = document.createElement('span');
      chip.className = 'filter-chip';
      chip.textContent = label;
      return chip;
   }

   static getSelectedCheckboxes(checkboxes) {
      return checkboxes.filter((checkbox) => checkbox.checked);
   }

   static getSelectedTypeValues(checkboxes, transportationRoute) {
      const selected = ExploreFilterBinder.getSelectedCheckboxes(checkboxes)
         .map((checkbox) => String(checkbox.value || ''));

      if (ExploreFilterBinder.hasTransportationRoute(transportationRoute) && !selected.includes('transportationRoute')) {
         selected.push('transportationRoute');
      }

      return selected;
   }

   static renderSelectedChips(chipContainer, checkboxes) {
      if (!chipContainer) {
         return;
      }

      const selectedLabels = ExploreFilterBinder.getSelectedCheckboxes(checkboxes)
         .map(ExploreFilterBinder.getCheckboxLabel);

      if (selectedLabels.length === 0) {
         chipContainer.replaceChildren(ExploreFilterBinder.createNoSelectionChip());
         return;
      }

      chipContainer.replaceChildren(...selectedLabels.map(ExploreFilterBinder.createFilterChip));
   }

   static createExploreFilterState({
      checkboxes,
      getTransportationRoute,
   } = {}) {
      function getCurrentSelection() {
         const transportationRoute = getTransportationRoute();

         return {
            transportationRoute,
            selectedTypes: ExploreFilterBinder.getSelectedTypeValues(checkboxes, transportationRoute),
         };
      }

      function getSelectedTypes() {
         return getCurrentSelection().selectedTypes;
      }

      function buildSearchIncludeFlags() {
         const { selectedTypes, transportationRoute } = getCurrentSelection();
         return ExploreFilter.buildExploreSearchIncludeFlags(selectedTypes, transportationRoute);
      }

      return { getSelectedTypes, buildSearchIncludeFlags };
   }

   static isDropdownOpen(multiSelect) {
      return multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS);
   }

   static setDropdownOpen(multiSelect, button, isOpen) {
      if (isOpen) {
         multiSelect.classList.add(ExploreFilterBinder.OPEN_CLASS);
      }
      else {
         multiSelect.classList.remove(ExploreFilterBinder.OPEN_CLASS);
      }

      DisclosureBinder.syncExpanded(button, isOpen);
   }

   static closeDropdown(multiSelect, button, restoreFocus) {
      ExploreFilterBinder.setDropdownOpen(multiSelect, button, false);

      if (!restoreFocus) {
         return;
      }

      DisclosureBinder.restoreFocus(button);
   }

   static bindDropdownEvents({
      multiSelect,
      button,
      dropdown,
   } = {}) {
      if (!multiSelect) {
         return;
      }

      if (!button) {
         return;
      }

      if (!dropdown) {
         return;
      }

      DisclosureBinder.connectControls(button, dropdown);
      DisclosureBinder.syncExpanded(
         button,
         ExploreFilterBinder.isDropdownOpen(multiSelect)
      );

      button.addEventListener('click', (event) => {
         event.stopPropagation();
         const willOpen = !ExploreFilterBinder.isDropdownOpen(multiSelect);
         ExploreFilterBinder.setDropdownOpen(multiSelect, button, willOpen);

         if (willOpen) {
            RevealScroller.scrollIntoView(dropdown, button);
         }
      });

      dropdown.addEventListener('click', (event) => {
         event.stopPropagation();
      });

      document.addEventListener('click', () => {
         ExploreFilterBinder.closeDropdown(multiSelect, button, false);
      });

      document.addEventListener('keydown', (event) => {
         if (!ExploreFilterBinder.isDropdownOpen(multiSelect)) {
            return;
         }

         if (!DisclosureBinder.shouldHandleEscape(event, multiSelect)) {
            return;
         }

         event.preventDefault();
         event.stopPropagation();
         ExploreFilterBinder.closeDropdown(multiSelect, button, true);
      });
   }

   static bindCheckboxEvents({
      checkboxes,
      getSelectedTypes,
      onAnimalsUnchecked,
      onChange,
      onSelectionChanged,
   } = {}) {
      checkboxes.forEach((checkbox) => {
         checkbox.addEventListener('change', () => {
            onSelectionChanged?.();

            if (!getSelectedTypes().includes(ItemType.ANIMAL)) {
               onAnimalsUnchecked?.();
            }

            onChange?.();
         });
      });
   }
}
