import { ItemButtonName } from '../../shared/itemButtonName.js';
import { ToggleButtonName } from '../../shared/toggleButtonName.js';
import { Strings } from '../../strings.js';

export class ScheduleItemResultsBuilder {
   static createEmptyState(emptyText) {
      const empty = document.createElement('div');
      empty.className = 'itin-empty';
      empty.textContent = emptyText;
      return empty;
   }

   static createSelectButton({
      name,
      isSelected,
      onSelect,
   } = {}) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'itin-add-btn schedule-item-select-btn';

      function updateButtonState() {
         const selected = isSelected();

         button.textContent = selected
            ? '✓'
            : Strings.itinerary.actions.addSymbol;
         button.classList.toggle('is-added', selected);
         ToggleButtonName.apply(
            button,
            ItemButtonName.fromTemplate(Strings.itinerary.scheduleItem.selectItem, name),
            selected
         );
      }

      button.addEventListener('click', (event) => {
         event.stopPropagation();
         onSelect();
      });

      updateButtonState();

      return {
         button,
         updateButtonState,
      };
   }

   static createResultRow({
      row,
      getId,
      getTitle,
      selectedRowId,
      renderRowLeft,
      onSelectRow,
   } = {}) {
      const id = getId(row);
      const isSelected = () => id === selectedRowId;

      const item = document.createElement('div');
      item.className = 'animal-result schedule-item-result';
      item.classList.toggle('is-selected', isSelected());

      const selectControl = ScheduleItemResultsBuilder.createSelectButton({
         name: getTitle(row),
         isSelected,
         onSelect: () => onSelectRow?.(row, id),
      });

      item.append(renderRowLeft(row), selectControl.button);
      item.addEventListener('click', () => {
         onSelectRow?.(row, id);
      });

      return item;
   }
}
