import { ItineraryPanelFragment } from '../itinerary/panel/components/itineraryPanelFragment.js';
import { DayPlannerActionAnnouncer } from '../itinerary/panel/dayPlannerActionAnnouncer.js';
import { ItinerarySettingsController } from '../itinerary/settings/itinerarySettingsController.js';
import { WheelBlocker } from '../itinerary/wizard/wheelBlocker.js';
import { ItineraryPageBootstrap } from './itineraryPageBootstrap.js';
import { ServiceWorkerRegistration } from '../offline/serviceWorkerRegistration.js';
import { SpeciesFragment } from '../overlays/speciesFragment.js';
import { PageNavigator } from '../shared/pageNavigator.js';
import { PointerFocusMarker } from '../shared/pointerFocusMarker.js';

export class ItineraryBootstrap {
   static initItineraryPage() {
      PointerFocusMarker.bindTextInputs();
      PageNavigator.bind();
      ServiceWorkerRegistration.register();

      const mountEl = ItineraryPanelFragment.getItineraryOverlayMountEl();
      if (!mountEl) return;

      DayPlannerActionAnnouncer.ensureLiveRegion();

      SpeciesFragment.initSpeciesOverlay();

      const refreshPanel = (options) => ItineraryPageBootstrap.refreshItineraryPageContent(
         mountEl,
         openWizard,
         options
      );
      const openWizard = ItineraryPageBootstrap.createWizardOpener(mountEl);

      WheelBlocker.blockMapWheelWhileWizardOpen(mountEl);
      ItineraryPageBootstrap.bindWizardEvents(openWizard);
      ItineraryPageBootstrap.bindPanelRefreshEvents(refreshPanel);
      ItinerarySettingsController.createItinerarySettingsController({
         gearEl: document.getElementById('itinerarySettingsGear'),
         mountEl,
      });

      void ItineraryPageBootstrap.initItineraryPageContent(refreshPanel);
   }
}
