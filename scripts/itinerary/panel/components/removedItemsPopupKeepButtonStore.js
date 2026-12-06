import { ItemButtonName } from '../../../shared/itemButtonName.js';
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
         ariaPressed: selected ? 'true' : 'false',
      };
   }

   static applyKeepOverrideButtonState(button, state, name) {
      button.classList.toggle('is-selected', state.selected);
      button.setAttribute('aria-pressed', state.ariaPressed);
      button.textContent = state.textContent;
      button.setAttribute('aria-label', ItemButtonName.fromLabel(state.textContent, name));
      button.title = state.title;
   }
}
