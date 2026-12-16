import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ItemView } from '../../../../../scripts/itinerary/panel/components/itemView.js';
import { RemovedItemsPopupAdjustmentBuilder } from '../../../../../scripts/itinerary/panel/components/removedItemsPopupAdjustmentBuilder.js';
import { RemovedItemsPopupContentRowsBuilder } from '../../../../../scripts/itinerary/panel/components/removedItemsPopupContentRowsBuilder.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';


test('Test_BuildAdjustmentRows_TestSpecs_ExpectRowsOrNull', () => {
   const originalSpec = RemovedItemsPopupAdjustmentBuilder.buildAdjustmentRowSpec;
   const originalRow = ItemView.makeItemRow;
   const lion = TestPlaces.animals.AFRICAN_LION;
   const tiger = TestPlaces.animals.AMUR_TIGER;
   const adjustments = [
      { ok: true, name: lion },
      { ok: false, name: tiger },
   ];

   RemovedItemsPopupAdjustmentBuilder.buildAdjustmentRowSpec = (adjustment) => (
      adjustment.ok ? { name: adjustment.name } : null
   );
   ItemView.makeItemRow = (spec) => ({ row: spec.name });

   using cleanup = deferCleanup(() => {
      RemovedItemsPopupAdjustmentBuilder.buildAdjustmentRowSpec = originalSpec;
      ItemView.makeItemRow = originalRow;
   });

   const rows = RemovedItemsPopupContentRowsBuilder.buildAdjustmentRows(adjustments);

   assert.deepEqual(rows, [{ row: lion }, null]);
});
