import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { ItineraryPanelFragment } from '../../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { RemovedItemsFragment } from '../../../../../scripts/itinerary/panel/components/removedItemsFragment.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { allTextFor, installPanelRowsTestHooks } from '../../../helpers/panelRowsTestSetup.mjs';
import { Strings } from '../../../../../scripts/strings.js';

const _removedAnimal = {
   species: 'African Lion',
   exhibit: 'Africa Savanna',
};


const _removedAttraction = {
   name: 'Conservation Carousel',
};


function _clickOverlay(overlay) {
   overlay.listeners.click?.({
      target: overlay,
      preventDefault() {},
      stopPropagation() {},
   });
}


installPanelRowsTestHooks();


installDomTestHooks();


let documentKeydownHandler;


let originalMount;


beforeEach(() => {
   documentKeydownHandler = null;
   originalMount = ItineraryPanelFragment.mountDismissablePopup;
   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         documentKeydownHandler = handler;
      }
   };
});


afterEach(() => {
   ItineraryPanelFragment.mountDismissablePopup = originalMount;
});


test('Test_ShowRemovedItemsPopup_TestMissingMount_ExpectNoOp', () => {
   const mount = createDomNode('div');

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: null,
      removed: { animals: [_removedAnimal] },
   });

   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestEmptyRemoved_ExpectNoOp', () => {
   const mount = createDomNode('div');

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [] },
   });

   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestAccept_ExpectKeptItems', () => {
   const mount = createDomNode('div');
   const accepted = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: {
         animals: [_removedAnimal],
         attractions: [_removedAttraction],
      },
      onAccept: (payload) => {
         accepted.push(payload);
      },
   });
   const keepButtons = mount.querySelectorAll('.itin-removed-keep-btn');
   keepButtons[Position.FIRST]?.click();
   keepButtons[Position.SECOND]?.click();
   mount.querySelector('.itin-finish')?.click();

   assert.equal(mount.children.length, 0);
   assert.deepEqual(accepted, [{
      animalsToKeep: [_removedAnimal],
      attractionsToKeep: [_removedAttraction.name],
   }]);
});


test('Test_ShowRemovedItemsPopup_TestCloseButton_ExpectDismiss', () => {
   const mount = createDomNode('div');
   const dismissCalls = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
      onDismiss: () => {
         dismissCalls.push('dismissed');
      },
   });
   mount.querySelector('.itin-close')?.click();

   assert.deepEqual(dismissCalls, ['dismissed']);
   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestOverlayClick_ExpectDismiss', () => {
   const mount = createDomNode('div');
   const dismissCalls = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
      onDismiss: () => {
         dismissCalls.push('overlay');
      },
   });
   const overlay = mount.querySelector('.itin-overlay');
   _clickOverlay(overlay);

   assert.deepEqual(dismissCalls, ['overlay']);
   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestToggleKeepOff_ExpectEmptyAccept', () => {
   const mount = createDomNode('div');
   const accepted = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
      onAccept: (payload) => {
         accepted.push(payload);
      },
   });
   const keepButton = mount.querySelector('.itin-removed-keep-btn');
   keepButton?.click();
   keepButton?.click();
   mount.querySelector('.itin-finish')?.click();

   assert.deepEqual(accepted, [{
      animalsToKeep: [],
      attractionsToKeep: [],
   }]);
});


test('Test_ShowRemovedItemsPopup_TestViewAlternatives_ExpectNavigates', () => {
   const mount = createDomNode('div');
   const viewedSteps = [];
   const talkName = 'African Lion';
   const location = 'Africa Savanna';

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: {
         guardiansTalks: [{
            name: talkName,
            location,
         }],
      },
      removePopupOnly: undefined,
      onViewAlternatives: (stepKey) => {
         viewedSteps.push(stepKey);
      },
   });
   const alternativesButton = mount.querySelector('.itin-removed-alt-btn');
   alternativesButton?.click();

   assert.deepEqual(viewedSteps, ['guardiansTalks']);
   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestEscape_ExpectSameAsCloseButton', () => {
   const mount = createDomNode('div');
   const dismissCalls = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
      onDismiss: () => {
         dismissCalls.push('escape');
      },
   });
   documentKeydownHandler({ key: 'Escape', preventDefault() {} });

   assert.deepEqual(dismissCalls, ['escape']);
   assert.equal(mount.children.length, 0);
});


test('Test_ShowRemovedItemsPopup_TestOtherKey_ExpectStaysOpen', () => {
   const mount = createDomNode('div');
   const dismissCalls = [];

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
      onDismiss: () => {
         dismissCalls.push('key');
      },
   });
   documentKeydownHandler({ key: 'Enter', preventDefault() {} });

   assert.deepEqual(dismissCalls, []);
   assert.equal(mount.children.length, 1);
});


test('Test_ShowRemovedItemsPopup_TestMount_ExpectAcceptFocusedAndHeadingFallback', () => {
   const mount = createDomNode('div');
   const mountOptions = [];
   ItineraryPanelFragment.mountDismissablePopup = (options) => {
      mountOptions.push(options);
      return { close() {}, dismiss() {} };
   };

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      removed: { animals: [_removedAnimal] },
   });
   const [options] = mountOptions;

   assert.equal(options.mountEl, mount);
   assert.equal(options.initialFocusEl, options.root.querySelector('.itin-finish'));
   assert.equal(options.restoreFocusToPanelHeading, true);
});


test('Test_RemovedItemsPopup_TestArrivalAdjustments_ExpectRendered', () => {
   const mount = document.createElement('div');

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      adjustments: [
         {
            type: 'arrivalTimeAdjusted',
            field: 'arrivalTime',
            previousValue: '09:00',
            value: '09:30',
            reason: 'arrivalOutsideAdmissionHours',
         },
      ],
   });

   const text = allTextFor(mount);

   assert.match(text, /Times Updated/);
   assert.match(text, /Arrival changed from 9:00 AM to 9:30 AM/);
   assert.match(text, /different admission hours/);
   assert.ok(
      mount.querySelector('.itin-panel-item'),
      'arrival adjustments should use the same item row styling as animals'
   );
   assert.equal(
      mount.querySelector('.itin-panel-item .itin-panel-thumb'),
      null,
      'arrival adjustments should not render an image placeholder'
   );
});


test('Test_RemovedItemsPopup_TestDepartureAdjustments_ExpectRendered', () => {
   const mount = document.createElement('div');

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      adjustments: [
         {
            type: 'departureTimeAdjusted',
            field: 'departureTime',
            previousValue: '18:30',
            value: '18:00',
            reason: 'departureOutsideOperatingHours',
         },
      ],
   });

   const text = allTextFor(mount);

   assert.match(text, /Times Updated/);
   assert.match(text, /Departure changed from 6:30 PM to 6:00 PM/);
   assert.match(text, /different operating hours/);
   assert.ok(
      mount.querySelector('.itin-panel-item'),
      'departure adjustments should use the same item row styling as animals'
   );
   assert.equal(
      mount.querySelector('.itin-panel-item .itin-panel-thumb'),
      null,
      'departure adjustments should not render an image placeholder'
   );
});


test('Test_RemovedItemsPopup_TestUnscheduledItems_ExpectRendered', () => {
   const mount = document.createElement('div');

   RemovedItemsFragment.showRemovedItemsPopup({
      mountEl: mount,
      unscheduled: {
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '09:00',
               end_time: '09:08',
            },
         ],
         attractions: [
            {
               name: 'Conservation Carousel',
               start_time: '09:08',
               end_time: '09:16',
            },
         ],
      },
   });

   const text = allTextFor(mount);

   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.unscheduledTitle));
   assert.match(text, /still on your itinerary/);
   assert.match(text, /African Lion/);
   assert.match(text, /Conservation Carousel/);
});
