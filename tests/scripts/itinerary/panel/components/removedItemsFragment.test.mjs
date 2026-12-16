import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ItineraryPanelFragment } from '../../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { RemovedItemsFragment } from '../../../../../scripts/itinerary/panel/components/removedItemsFragment.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { allTextFor, installPanelRowsTestHooks } from '../../../helpers/panelRowsTestSetup.mjs';
import { Strings } from '../../../../../scripts/strings.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const ITIN_PANEL_ITEM_ITIN_PANEL_THUMB = '.itin-panel-item .itin-panel-thumb';
const TIME_09_00 = ZooClockTimeHelper.timeKeyString(9, 0);
const TIME_09_08 = ZooClockTimeHelper.timeKeyString(9, 8);
const _removedAnimal = {
   species: AFRICAN_LION,
   exhibit: AFRICA_SAVANNA,
};


const _removedAttraction = {
   name: CONSERVATION_CAROUSEL,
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
   const talkName = AFRICAN_LION;
   const location = AFRICA_SAVANNA;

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
            previousValue: TIME_09_00,
            value: ZooClockTimeHelper.timeKeyString(9, 30),
            reason: 'arrivalOutsideAdmissionHours',
         },
      ],
   });

   const text = allTextFor(mount);

   assert.match(text, /Times Updated/);
   assert.match(text, new RegExp(
      `Arrival changed from ${ZooClockTimeHelper.displayString(9, 0)} to ${ZooClockTimeHelper.displayString(9, 30)}`
   ));
   assert.match(text, /different admission hours/);
   assert.ok(
      mount.querySelector('.itin-panel-item'),
      'arrival adjustments should use the same item row styling as animals'
   );
   assert.equal(
      mount.querySelector(ITIN_PANEL_ITEM_ITIN_PANEL_THUMB),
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
            previousValue: ZooClockTimeHelper.timeKeyString(18, 30),
            value: ZooClockTimeHelper.timeKeyString(18, 0),
            reason: 'departureOutsideOperatingHours',
         },
      ],
   });

   const text = allTextFor(mount);

   assert.match(text, /Times Updated/);
   assert.match(text, new RegExp(
      `Departure changed from ${ZooClockTimeHelper.displayString(18, 30)} to ${ZooClockTimeHelper.displayString(18, 0)}`
   ));
   assert.match(text, /different operating hours/);
   assert.ok(
      mount.querySelector('.itin-panel-item'),
      'departure adjustments should use the same item row styling as animals'
   );
   assert.equal(
      mount.querySelector(ITIN_PANEL_ITEM_ITIN_PANEL_THUMB),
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
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_09_00,
               end_time: TIME_09_08,
            },
         ],
         attractions: [
            {
               name: CONSERVATION_CAROUSEL,
               start_time: TIME_09_08,
               end_time: ZooClockTimeHelper.timeKeyString(9, 16),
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
