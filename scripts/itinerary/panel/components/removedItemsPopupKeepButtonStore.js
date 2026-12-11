import { ItemButtonName } from '../../../shared/itemButtonName.js';
import { ToggleButtonName } from '../../../shared/toggleButtonName.js';
import { Strings } from '../../../strings.js';

export class RemovedItemsPopupKeepButtonStore {
   static getKeepOverrideButtonState(
      isSelected,
      strings = Strings
   ) {
      const selected = Boolean(isSelected);
      const removedItemsStrings = strings.itinerary.removedItems;

      return {
         selected,
         textContent: selected
            ? strings.itinerary.dayPlanner.remove
            : removedItemsStrings.keepInItinerary,
         title: selected ? removedItemsStrings.removeFromItineraryHint : '',
      };
   }

   static applyKeepOverrideButtonState(button, state, name, strings = Strings) {
      button.classList.toggle('is-selected', state.selected);
      button.textContent = state.textContent;
      ToggleButtonName.apply(
         button,
         ItemButtonName.fromTemplate(strings.itinerary.removedItems.keepOrRemoveAria, name),
         state.selected
      );
      button.title = state.title;
   }
}
