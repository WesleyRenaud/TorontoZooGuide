import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItineraryPanelFocus } from '../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { RowActionPresenter } from '../../../../scripts/itinerary/panel/rowActionPresenter.js';
import { ScheduleItemSearcher } from '../../../../scripts/itinerary/panel/scheduleItemSearcher.js';
import { ScheduleItemKeySeparator } from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const GIANT_PANDA = 'Giant Panda';
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);
const TIME_1_30_PM = ZooClockTimeHelper.displayString(13, 30);
const TIME_2_30_PM = ZooClockTimeHelper.displayString(14, 30);
const TIME_3_00_PM = ZooClockTimeHelper.displayString(15, 0);

test('Test_CanShowItineraryItemScheduleControls_TestPureTransportation_ExpectFalse', () => {
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const item = { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: false };

   const canShow = RowActionPresenter.canShowItineraryItemScheduleControls(itemType, item);

   assert.equal(canShow, false);
});


test('Test_CanShowItineraryItemScheduleControls_TestAttractionTransportation_ExpectTrue', () => {
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const item = { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: true };

   const canShow = RowActionPresenter.canShowItineraryItemScheduleControls(itemType, item);

   assert.equal(canShow, true);
});


test('Test_CanShowItineraryItemScheduleControls_TestAnimal_ExpectTrue', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA };

   const canShow = RowActionPresenter.canShowItineraryItemScheduleControls(itemType, item);

   assert.equal(canShow, true);
});


test('Test_CanShowItineraryItemScheduleControls_TestAttraction_ExpectTrue', () => {
   const itemType = ScheduleItemKind.ATTRACTION.itemType;
   const item = { name: TestPlaces.attractions.CONSERVATION_CAROUSEL };

   const canShow = RowActionPresenter.canShowItineraryItemScheduleControls(itemType, item);

   assert.equal(canShow, true);
});


test('Test_BuildUnscheduleRowProps_TestPureTransportation_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const item = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: false,
      start_time: TIME_2_30_PM,
      end_time: TIME_3_00_PM,
   };

   const props = RowActionPresenter.buildUnscheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildUnscheduleRowProps_TestAttractionTransportation_ExpectUnschedule', () => {
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const item = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: true,
      start_time: TIME_2_30_PM,
      end_time: TIME_3_00_PM,
   };

   const props = RowActionPresenter.buildUnscheduleRowProps(itemType, item, () => {});

   assert.equal(props.actionLabel, 'Unschedule');
   assert.equal(typeof props.onAction, 'function');
});


test('Test_BuildScheduleRowProps_TestUnscheduledAnimal_ExpectScheduleAction', () => {
   const requests = [];
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };

   const props = RowActionPresenter.buildScheduleRowProps(
      itemType,
      item,
      (request) => {
         requests.push(request);
      }
   );
   props.onAction();

   const request = requests.at(Position.FIRST);

   assert.equal(props.actionLabel, 'Schedule');
   assert.equal(request.itemType, itemType);
   assert.ok(request.row);
});


test('Test_BuildScheduleRowProps_TestScheduledAnimal_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, start_time: TIME_1_00_PM, end_time: TIME_1_30_PM };

   const props = RowActionPresenter.buildScheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildScheduleRowProps_TestPureTransportation_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const item = { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: false };

   const props = RowActionPresenter.buildScheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildScheduleRowProps_TestMissingCallback_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA };

   const props = RowActionPresenter.buildScheduleRowProps(itemType, item, null);

   assert.deepEqual(props, {});
});


test('Test_BuildUnscheduleRowProps_TestMissingCallback_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, start_time: TIME_1_00_PM, end_time: TIME_1_30_PM };

   const props = RowActionPresenter.buildUnscheduleRowProps(itemType, item, null);

   assert.deepEqual(props, {});
});


test('Test_BuildUnscheduleRowProps_TestUnscheduledAnimal_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA };

   const props = RowActionPresenter.buildUnscheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildUnscheduleRowProps_TestMissingKey_ExpectEmpty', () => {
   const originalKey = ScheduleItemSearcher.getItineraryItemKey;
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, start_time: TIME_1_00_PM, end_time: TIME_1_30_PM };
   ScheduleItemSearcher.getItineraryItemKey = () => '';

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.getItineraryItemKey = originalKey;
   });

   const props = RowActionPresenter.buildUnscheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildScheduleRowProps_TestMissingTaggedRow_ExpectEmpty', () => {
   const originalTag = ScheduleItemSearcher.tagScheduleItemRow;
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };
   ScheduleItemSearcher.tagScheduleItemRow = () => null;

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.tagScheduleItemRow = originalTag;
   });

   const props = RowActionPresenter.buildScheduleRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildUnscheduleRowProps_TestOnAction_ExpectCallback', () => {
   const requests = [];
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const species = GIANT_PANDA;
   const exhibit = 'Bamboo';
   const item = {
      species,
      exhibit,
      start_time: TIME_1_00_PM,
      end_time: TIME_1_30_PM,
   };

   const props = RowActionPresenter.buildUnscheduleRowProps(
      itemType,
      item,
      (request) => {
         requests.push(request);
      }
   );
   props.onAction();

   assert.deepEqual(requests, [{
      itemType,
      key: [species, exhibit].join(ScheduleItemKeySeparator.VALUE),
   }]);
});


test('Test_BuildRemoveRowProps_TestSecondary_ExpectRemove', () => {
   const requests = [];
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };

   const props = RowActionPresenter.buildRemoveRowProps(
      itemType,
      item,
      (request) => {
         requests.push(request);
      }
   );
   props.onSecondaryAction();

   assert.equal(props.secondaryActionLabel, 'Remove');
   assert.equal(
      props.secondaryActionFocusKey,
      ItineraryPanelFocus.removeFocusKey(itemType, ScheduleItemSearcher.getItineraryItemKey(itemType, item))
   );
   assert.equal(requests.length, 1);
});


test('Test_BuildRemoveRowProps_TestPrimary_ExpectRemove', () => {
   const requests = [];
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };

   const props = RowActionPresenter.buildRemoveRowProps(
      itemType,
      item,
      (request) => {
         requests.push(request);
      },
      { useSecondaryAction: false }
   );
   props.onAction();

   assert.equal(props.actionLabel, 'Remove');
   assert.equal(
      props.actionFocusKey,
      ItineraryPanelFocus.removeFocusKey(itemType, ScheduleItemSearcher.getItineraryItemKey(itemType, item))
   );
   assert.equal(requests.length, 1);
});


test('Test_BuildRemoveRowProps_TestMissingCallback_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA };

   const props = RowActionPresenter.buildRemoveRowProps(itemType, item, null);

   assert.deepEqual(props, {});
});


test('Test_BuildRemoveRowProps_TestMissingKey_ExpectEmpty', () => {
   const originalKey = ScheduleItemSearcher.getItineraryItemKey;
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };
   ScheduleItemSearcher.getItineraryItemKey = () => '';

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.getItineraryItemKey = originalKey;
   });

   const props = RowActionPresenter.buildRemoveRowProps(itemType, item, () => {});

   assert.deepEqual(props, {});
});


test('Test_BuildRowScheduleActionProps_TestCombined_ExpectMerged', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = { species: GIANT_PANDA, exhibit: 'Bamboo' };

   const props = RowActionPresenter.buildRowScheduleActionProps(
      itemType,
      item,
      {
         onScheduleItem: () => {},
         onRemoveItem: () => {},
      }
   );

   assert.equal(props.actionLabel, 'Schedule');
   assert.equal(props.secondaryActionLabel, 'Remove');
});


test('Test_BuildRowScheduleActionProps_TestTransportationOnlyAnimal_ExpectNoActions', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const item = {
      species: TestPlaces.animals.MASAI_GIRAFFE,
      exhibit: TestPlaces.exhibits.AFRICA_SAVANNA,
      added_by_transportation: true,
   };

   const props = RowActionPresenter.buildRowScheduleActionProps(
      itemType,
      item,
      {
         onScheduleItem: () => {},
         onRemoveItem: () => {},
      }
   );

   assert.deepEqual(props, {});
});
