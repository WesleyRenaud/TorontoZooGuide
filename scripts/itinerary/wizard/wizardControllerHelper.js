import { ItineraryCardModal } from '../itineraryCardModal.js';
import { ItineraryPanelFocus } from '../panel/itineraryPanelFocus.js';

export class WizardControllerHelper {
   static async loadDefaultSelectionStepConfigs() {
      const { WizardSelectionStepFactory } = await import(
         './wizardSelectionStepFactory.js'
      );

      return WizardSelectionStepFactory.buildWizardSelectionStepConfigs();
   }

   static clearWizard(mountEl) {
      ItineraryCardModal.release();
      mountEl?.replaceChildren();
   }

   static clearWizardAfterSave(mountEl) {
      WizardControllerHelper.clearWizard(mountEl);
      ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_EDIT_ITINERARY);

      if (!ItineraryPanelFocus.isLostFocus(document.activeElement)) {
         return;
      }

      ItineraryPanelFocus.restoreAfterPanelRefresh();
   }

   static closeWizard(mountEl) {
      WizardControllerHelper.clearWizard(mountEl);
   }
}
