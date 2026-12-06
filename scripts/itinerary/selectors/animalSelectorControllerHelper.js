import { AnimalSelectorModel } from './animalSelector/animalSelectorModel.js';
import { AnimalSelectorRenderer } from './animalSelector/animalSelectorRenderer.js';
import { ConfirmFragment } from '../panel/components/confirmFragment.js';
import { Strings } from '../../strings.js';
import { FormatString } from '../../strings/formatString.js';

export class AnimalSelectorControllerHelper {
   static TITLE_PARAM = 'title';
   static EXHIBIT_PARAM = 'exhibit';

   static getAnimalTitle(row) {
      return AnimalSelectorModel.getAnimalTitleLine(row);
   }

   static getAnimalItemName(row) {
      return FormatString.formatString(Strings.itinerary.selectors.animalButtonName, {
         [AnimalSelectorControllerHelper.TITLE_PARAM]: AnimalSelectorModel.getAnimalTitleLine(row),
         [AnimalSelectorControllerHelper.EXHIBIT_PARAM]: AnimalSelectorModel.getAnimalSubtitle(row),
      });
   }

   static buildAnimalSearchPayload(query, includeOffDisplayAnimals) {
      return {
         query,
         includeAnimals: true,
         includeOffDisplayAnimals,
         forItinerary: true,
      };
   }

   static shouldConfirmOffDisplayAnimal({
      row,
      isSelected,
      includeOffDisplayAnimals,
   } = {}) {
      if (isSelected) {
         return false;
      }

      if (!includeOffDisplayAnimals) {
         return false;
      }

      return AnimalSelectorModel.isLikelyOffDisplayAnimal(row);
   }

   static promptForOffDisplayAnimalSelection(row, proceed) {
      ConfirmFragment.showItineraryConfirmPopup({
         title: Strings.itinerary.confirmation.animalMayBeOffDisplay,
         message: AnimalSelectorModel.buildOffDisplayWarningMessage(row),
         confirmText: Strings.itinerary.actions.add,
         cancelText: Strings.itinerary.actions.cancel,
         onConfirm: proceed,
      });
   }

   static renderOffDisplayAnimalControls({ bodyEl, rerunSearch, onChange }) {
      AnimalSelectorRenderer.renderIncludeOffDisplayToggle({
         bodyEl,
         rerunSearch,
         onChange,
      });
   }
}
