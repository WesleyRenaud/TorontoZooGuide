import { FocusFromParser } from '../focus/focusFromParser.js';
import { ItineraryService } from '../itinerary/itineraryService.js';
import { DateContext } from '../map/dateContext.js';
import { ExploreMenuCollapse } from '../map/exploreMenuCollapse.js';
import { MapControlsBinder } from '../map/mapControlsBinder.js';
import { MapTopBarVisitPresenter } from '../map/mapTopBarVisitPresenter.js';
import { OfflineRecovery } from '../offline/offlineRecovery.js';
import { ExploreFilter } from '../search/exploreFilter.js';
import { SearchController } from '../search/searchController.js';
import { ItemType } from '../shared/enums/itemType.js';
import { ResultsStatus } from '../shared/resultsStatus.js';

export class MapPageBootstrap {
   static getMapPageElements() {
      return {
         mapInner: document.getElementById('mapInner'),
         mapPreset: document.getElementById('mapPreset'),
         mapDateInput: document.getElementById('mapDate'),
         showMapLabelsCheckbox: document.getElementById('showMapLabels'),
         includeOffDisplayCheckbox: document.getElementById('includeOffDisplayAnimals'),
         includeClosedRestaurantsCheckbox: document.getElementById('includeClosedRestaurants'),
         includeClosedRestroomsCheckbox: document.getElementById('includeClosedRestrooms'),
         includeClosedGiftShopsCheckbox: document.getElementById('includeClosedGiftShops'),
         includeClosedAttractionsCheckbox: document.getElementById('includeClosedAttractions'),
         transportationRoutesEl: document.getElementById('transportationRoutes'),
         animalSearchInput: document.getElementById('animalSearch'),
         animalSearchResultsEl: document.getElementById('animalSearchResults'),
         exploreUpdatesListEl: document.getElementById('exploreUpdatesList'),
         tooltipEl: document.getElementById('tooltip'),
         hoverTooltipEl: document.getElementById('hoverTooltip'),
         mapDateField: document.getElementById('mapDateField'),
      };
   }

   static hasRequiredMapPageElements({
      mapInner,
      mapPreset,
      mapDateInput,
      tooltipEl,
   } = {}) {
      return Boolean(mapInner && mapPreset && mapDateInput && tooltipEl);
   }

   static isCoordinateEditingEnabled() {
      const urlParams = new URLSearchParams(window.location.search);
      return urlParams.get('editCoords') === '1';
   }

   static getSelectedTransportationRoute() {
      return Array.from(document.querySelectorAll('input[name="transportationRoute-zoomobile"]'))
         .find((radio) => radio.checked)
         ?.value ?? 'none';
   }

   static clearAnimalSearchResults(resultsEl) {
      if (!resultsEl) {
         return;
      }

      resultsEl.replaceChildren();
      ResultsStatus.clear(resultsEl);
   }

   static createMapDateContextGetter({
      mapPreset,
      mapDateInput,
   } = {}) {
      return async () => {
         const preset = mapPreset?.value || '';
         const dateStr = mapDateInput?.value?.trim?.() || '';
         return await DateContext.buildMapDateContext(preset, dateStr);
      };
   }

   static createRuntimeOptions(elements, {
      getSelectedTypes,
      updates,
   } = {}) {
      return {
         mapInner: elements.mapInner,
         tooltipEl: elements.tooltipEl,
         hoverTooltipEl: elements.hoverTooltipEl,
         showMapLabelsCheckbox: elements.showMapLabelsCheckbox,
         enableCoordinateEditing: MapPageBootstrap.isCoordinateEditingEnabled(),
         getIncludeOffDisplay: () => elements.includeOffDisplayCheckbox?.checked ?? false,
         getIncludeClosedRestaurants: () => elements.includeClosedRestaurantsCheckbox?.checked ?? false,
         getIncludeClosedRestrooms: () => elements.includeClosedRestroomsCheckbox?.checked ?? false,
         getIncludeClosedGiftShops: () => elements.includeClosedGiftShopsCheckbox?.checked ?? false,
         getIncludeClosedAttractions: () => elements.includeClosedAttractionsCheckbox?.checked ?? false,
         getTransportationRoute: () => MapPageBootstrap.getSelectedTransportationRoute(),
         getSelectedTypes,
         onDateContextChange: (dateCtx) => updates?.refresh?.(dateCtx),
      };
   }

   static initMapExploreFilter({
      onChange,
   } = {}) {
      return ExploreFilter.initExploreTypeFilter({
         onChange,
      });
   }

   static initMapSearch({
      elements,
      explore,
      updater,
   } = {}) {
      return SearchController.initSearch({
         inputEl: elements.animalSearchInput,
         resultsEl: elements.animalSearchResultsEl,
         getIncludeFlags: () => ({
            ...explore.buildSearchIncludeFlags(),
            includeClosedRestaurants: elements.includeClosedRestaurantsCheckbox?.checked ?? false,
            includeClosedRestrooms: elements.includeClosedRestroomsCheckbox?.checked ?? false,
            includeClosedGiftShops: elements.includeClosedGiftShopsCheckbox?.checked ?? false,
            includeClosedAttractions: elements.includeClosedAttractionsCheckbox?.checked ?? false,
         }),
         getContext: MapPageBootstrap.createMapDateContextGetter(elements),
         onFocusRow: (row) => {
            ExploreMenuCollapse.collapseAndShowMap();

            return updater.focusFromSearchRow(row);
         },
      });
   }

   static initMapPageControls({
      elements,
      updater,
      getSearch,
      explore,
      syncPinKeyVisibility,
      earliestSelectableNoon,
   } = {}) {
      let shownVisit = null;
      let mapControls = null;
      const displayToggleCheckboxes = [
         elements.includeOffDisplayCheckbox,
         elements.includeClosedRestaurantsCheckbox,
         elements.includeClosedRestroomsCheckbox,
         elements.includeClosedGiftShopsCheckbox,
         elements.includeClosedAttractionsCheckbox,
      ];

      const updateAndRemember = async (preset, dateStr, updateMap, refreshVisit) => {
         const field = elements.mapDateField;
         const previous = shownVisit && {
            ...shownVisit,
            readout: field.querySelector('.map-date-readout-when').textContent,
         };

         const transportationRoute = MapPageBootstrap.getSelectedTransportationRoute();
         const displayToggles = displayToggleCheckboxes.map((checkbox) => ({
            checkbox,
            checked: checkbox.checked,
         }));
         const filterSelection = explore.captureSelection();
         const updated = updateMap();
         getSearch()?.refresh?.();
         if (refreshVisit) {
            void MapTopBarVisitPresenter.refresh(field, {
               preset,
               isoDate: dateStr,
               getZooHours: ItineraryService.getZooHours,
            });
         }

         if (await updated) {
            shownVisit = { preset, dateStr, transportationRoute, displayToggles, filterSelection };
         }
         else if (previous) {
            MapControlsBinder.restoreShownVisit({
               mapPreset: elements.mapPreset,
               mapDateInput: elements.mapDateInput,
               mapDateField: field,
               fp: mapControls.flatpickr,
               transportationRouteRadios: document.querySelectorAll('input[name="transportationRoute-zoomobile"]'),
               ...previous,
            });
         }
         else {
            OfflineRecovery.retryWhenOnline(() => MapPageBootstrap.triggerInitialMapUpdate(elements.mapPreset));
         }

         syncPinKeyVisibility();
         if (!explore.getSelectedTypes().includes(ItemType.ANIMAL)) {
            MapPageBootstrap.clearAnimalSearchResults(elements.animalSearchResultsEl);
         }
      };

      mapControls = MapControlsBinder.initMapControls({
         mapPreset: elements.mapPreset,
         mapDateInput: elements.mapDateInput,
         includeOffDisplayCheckbox: elements.includeOffDisplayCheckbox,
         includeClosedRestaurantsCheckbox: elements.includeClosedRestaurantsCheckbox,
         includeClosedRestroomsCheckbox: elements.includeClosedRestroomsCheckbox,
         includeClosedGiftShopsCheckbox: elements.includeClosedGiftShopsCheckbox,
         includeClosedAttractionsCheckbox: elements.includeClosedAttractionsCheckbox,
         transportationRouteRadios: document.querySelectorAll('input[name="transportationRoute-zoomobile"]'),
         earliestSelectableNoon,
         onUpdate: (preset, dateStr) => updateAndRemember(
            preset,
            dateStr,
            () => updater.updateMap(preset, dateStr, null),
            true,
         ),
      });

      return () => MapControlsBinder.updateMapForCurrentControls({
         mapPreset: elements.mapPreset,
         mapDateInput: elements.mapDateInput,
         fp: mapControls.flatpickr,
         onUpdate: (preset, dateStr) => updateAndRemember(
            preset,
            dateStr,
            () => updater.refetchWithCurrentControls(null),
            false,
         ),
      });
   }

   static initMapDeepLinkFocus(updater) {
      FocusFromParser.initFocusFromQuery({
         onFocus: (rowOrSpec) => {
            updater.focusFromDeepLink(rowOrSpec);
         },
      });
   }

   static triggerInitialMapUpdate(mapPreset) {
      mapPreset.dispatchEvent(new Event('change'));
   }
}
