import { ItemButtonName } from '../../shared/itemButtonName.js';
import { ToggleButtonName } from '../../shared/toggleButtonName.js';
import { Strings } from '../../strings.js';
import { ScheduleConflictChecker } from '../wizard/scheduleConflictChecker.js';

export class ScheduleTimeConflictButtonStore {
   static getConflictSelectionButtonState(
      selection,
      item,
      strings = Strings
   ) {
      const selected = ScheduleConflictChecker.isConflictItemSelected(selection, item);
      const selectable = ScheduleConflictChecker.canSelectConflictItem(selection, item);
      const requiresTrimOverride = ScheduleConflictChecker.conflictItemRequiresTrimOverride(
         selection,
         item
      );

      return {
         selected,
         selectable,
         requiresTrimOverride,
         disabled: !selected && !selectable,
         textContent: selected
            ? strings.itinerary.actions.remove
            : strings.itinerary.actions.addSymbol,
         ariaLabel: ItemButtonName.fromTemplate(strings.itinerary.aria.addToItinerary, item.name),
      };
   }

   static applyConflictSelectionButtonState(button, state) {
      button.disabled = state.disabled;
      button.classList.toggle('is-added', state.selected);
      button.classList.toggle(
         'requires-trim-override',
         state.requiresTrimOverride
      );
      button.textContent = state.textContent;
      ToggleButtonName.apply(button, state.ariaLabel, state.selected);
   }
}
