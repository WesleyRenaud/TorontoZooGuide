import assert from 'node:assert/strict';
import test from 'node:test';

import { MapControlsBinder } from '../../../scripts/map/mapControlsBinder.js';
import { MapPageBootstrap } from '../../../scripts/pages/mapPageBootstrap.js';
import { MapTopBarVisitPresenter } from '../../../scripts/map/mapTopBarVisitPresenter.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { ResultsStatus } from '../../../scripts/shared/resultsStatus.js';
import { Strings } from '../../../scripts/strings.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


const SPECIFIC_DAY = Strings.map.presetIds.specificDay;
const SUMMER = Strings.map.presetIds.summer;
const VISIT_DATE = VisitDateValidator.isoDateString(2026, 6, 15);
const VISIT_READOUT = `Mon, Jun 15 · ${ZooClockTimeHelper.displayString(9, 30)} - ${ZooClockTimeHelper.displayString(16, 30)}`;


function _setupControls() {
   const mapPreset = createDomNode('select');
   const mapDateInput = createDomNode('input');
   const mapDateField = createDomNode('div', 'map-date-field');
   const readout = createDomNode('span', 'map-date-readout-when');
   mapDateInput.style = {};
   mapDateField.style = {};
   mapDateField.querySelector = (selector) => (
      selector === '.map-date-readout-when' ? readout : (selector === 'input' ? null : createDomNode('span', 'map-date-readout'))
   );
   mapDateField.querySelectorAll = () => [];
   mapPreset.value = SPECIFIC_DAY;
   mapDateInput.value = VISIT_DATE;

   const displayToggles = {};
   for (const name of [
      'includeOffDisplayCheckbox',
      'includeClosedRestaurantsCheckbox',
      'includeClosedRestroomsCheckbox',
      'includeClosedGiftShopsCheckbox',
      'includeClosedAttractionsCheckbox',
   ]) {
      const checkbox = createDomNode('input');
      checkbox.type = 'checkbox';
      checkbox.checked = false;
      displayToggles[name] = checkbox;
   }

   const transportationRouteRadios = ['none', 'current', 'summer', 'winter'].map((value) => ({
      value,
      checked: value === 'none',
   }));
   const originalQueryAll = document.querySelectorAll;
   document.querySelectorAll = (selector) => (
      selector === 'input[name="transportationRoute-zoomobile"]'
         ? transportationRouteRadios
         : originalQueryAll.call(document, selector)
   );

   const updates = [];
   const originalInit = MapControlsBinder.initMapControls;
   const originalRefresh = MapTopBarVisitPresenter.refresh;
   let onUpdate = null;

   const dateSets = [];
   MapControlsBinder.initMapControls = (options) => {
      onUpdate = options.onUpdate;
      return {
         flatpickr: {
            setDate: (dateStr, triggerChange) => dateSets.push([dateStr, triggerChange]),
         },
      };
   };
   MapTopBarVisitPresenter.refresh = async (_field, { preset }) => {
      MapTopBarVisitPresenter.apply(
         mapDateField,
         preset === SPECIFIC_DAY ? VISIT_READOUT : ''
      );
   };

   const cleanup = deferCleanup(() => {
      document.querySelectorAll = originalQueryAll;
      MapControlsBinder.initMapControls = originalInit;
      MapTopBarVisitPresenter.refresh = originalRefresh;
      OfflineRecovery.retryPending();
   });

   return {
      cleanup,
      mapPreset,
      mapDateInput,
      readout,
      updates,
      dateSets,
      transportationRouteRadios,
      elements: {
         mapPreset,
         mapDateInput,
         mapDateField,
         ...displayToggles,
      },
      onUpdate: (...args) => onUpdate(...args),
   };
}


test('Test_ClearAnimalSearchResults_TestResultsAndStatus_ExpectCleared', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const resultsEl = createDomNode('div', 'animal-search-results');
   const statusEl = createDomNode('div', 'results-status');

   bodyEl.append(resultsEl, statusEl);
   resultsEl.appendChild(createDomNode('div', 'animal-result'));
   ResultsStatus.update(resultsEl, 1);

   MapPageBootstrap.clearAnimalSearchResults(resultsEl);

   assert.equal(resultsEl.children.length, 0);
   assert.equal(statusEl.textContent, '');
});


test('Test_ClearAnimalSearchResults_TestMissingResults_ExpectNoOp', () => {
   MapPageBootstrap.clearAnimalSearchResults(null);
});


test('Test_InitMapPageControls_TestFailedSwitch_ExpectDropdownBackOnLoadedView', async () => {
   const controls = _setupControls();
   using cleanup = controls.cleanup;
   let loaded = true;

   MapPageBootstrap.initMapPageControls({
      elements: controls.elements,
      updater: {
         updateMap: async (preset, dateStr) => {
            controls.updates.push([preset, dateStr]);
            return loaded;
         },
      },
      getSearch: () => null,
      earliestSelectableNoon: null,
   });

   console.log(SPECIFIC_DAY, typeof controls.onUpdate);
   await controls.onUpdate(SPECIFIC_DAY, VISIT_DATE);
   assert.equal(controls.readout.textContent, VISIT_READOUT);

   loaded = false;
   controls.mapPreset.value = SUMMER;
   await controls.onUpdate(SUMMER, VISIT_DATE);

   assert.equal(controls.mapPreset.value, SPECIFIC_DAY);
   assert.equal(controls.mapDateInput.value, VISIT_DATE);
   assert.equal(controls.mapDateInput.style.display, 'inline-block');
   assert.equal(controls.readout.textContent, VISIT_READOUT);
   assert.deepEqual(controls.dateSets, [[VisitDateValidator.parseLocalDate(VISIT_DATE), false]]);
});


test('Test_InitMapPageControls_TestFailedFirstLoad_ExpectControlsUnchanged', async () => {
   const controls = _setupControls();
   using cleanup = controls.cleanup;

   MapPageBootstrap.initMapPageControls({
      elements: controls.elements,
      updater: {
         updateMap: async () => false,
      },
      getSearch: () => null,
      earliestSelectableNoon: null,
   });

   controls.mapPreset.value = SUMMER;
   await controls.onUpdate(SUMMER, VISIT_DATE);

   assert.equal(controls.mapPreset.value, SUMMER);
});


test('Test_InitMapPageControls_TestFailedRouteChoice_ExpectShownRouteChoiceRestored', async () => {
   const controls = _setupControls();
   using cleanup = controls.cleanup;
   let loaded = true;

   MapPageBootstrap.initMapPageControls({
      elements: controls.elements,
      updater: {
         updateMap: async () => loaded,
      },
      getSearch: () => null,
      earliestSelectableNoon: null,
   });

   const choose = async (choice) => {
      controls.transportationRouteRadios.forEach((radio) => {
         radio.checked = radio.value === choice;
      });
      await controls.onUpdate(SPECIFIC_DAY, VISIT_DATE);
   };
   const selected = () => controls.transportationRouteRadios
      .filter((radio) => radio.checked)
      .map((radio) => radio.value);

   await controls.onUpdate(SPECIFIC_DAY, VISIT_DATE);

   for (const [shown, failed] of [
      ['current', 'none'],
      ['none', 'current'],
      ['summer', 'winter'],
   ]) {
      loaded = true;
      await choose(shown);
      assert.deepEqual(selected(), [shown]);

      loaded = false;
      await choose(failed);
      assert.deepEqual(selected(), [shown]);
   }
});


test('Test_InitMapPageControls_TestFailedDisplayToggles_ExpectEachShownCheckboxRestored', async (t) => {
   for (const [name, label] of [
      ['includeOffDisplayCheckbox', 'OffDisplay'],
      ['includeClosedRestaurantsCheckbox', 'ClosedRestaurants'],
      ['includeClosedRestroomsCheckbox', 'ClosedRestrooms'],
      ['includeClosedGiftShopsCheckbox', 'ClosedGiftShops'],
      ['includeClosedAttractionsCheckbox', 'ClosedAttractions'],
   ]) {
      await t.test(label, async () => {
         const controls = _setupControls();
         using cleanup = controls.cleanup;
         const checkbox = controls.elements[name];
         let loaded = true;

         MapPageBootstrap.initMapPageControls({
            elements: controls.elements,
            updater: {
               updateMap: async () => loaded,
            },
            getSearch: () => null,
            earliestSelectableNoon: null,
         });

         const toggle = async () => {
            checkbox.checked = !checkbox.checked;
            await controls.onUpdate(SPECIFIC_DAY, VISIT_DATE);
         };

         await controls.onUpdate(SPECIFIC_DAY, VISIT_DATE);

         loaded = false;
         await toggle();
         assert.equal(checkbox.checked, false);

         loaded = true;
         await toggle();
         assert.equal(checkbox.checked, true);

         loaded = false;
         await toggle();
         assert.equal(checkbox.checked, true);
      });
   }
});
