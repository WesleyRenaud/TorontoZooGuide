import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { EntityClosedFormController } from '../../../../../scripts/consoleOperations/forms/entityClosedFormController.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { RestaurantClosureController } from '../../../../../scripts/consoleOperations/restaurants/controllers/restaurantClosureController.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';


function _captureClosedForm() {
   const original = EntityClosedFormController.createEntityClosedFormController;
   let captured;
   EntityClosedFormController.createEntityClosedFormController = (options) => {
      captured = options;
      return { created: true };
   };
   return {
      getCaptured: () => captured,
      restore: () => {
         EntityClosedFormController.createEntityClosedFormController = original;
      },
   };
}


test('Test_CreateRestaurantClosureOverrideController_TestWiring_ExpectLoadOptions', () => {
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   RestaurantClosureController.createRestaurantClosureOverrideController({ restaurantEl: {} });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadRestaurants);
   assert.equal(capture.getCaptured().entityLabel, Strings.entityLabels.restaurant);
});


test('Test_CreateRestaurantClosureOverrideController_TestSubmitClosedStatus_ExpectPayload', async () => {
   const restaurant = 'Peaks';
   const message = 'm';
   const capture = _captureClosedForm();
   const originalSet = ConsoleOperationsClient.setRestaurantClosureOverride;
   ConsoleOperationsClient.setRestaurantClosureOverride = async (payload) => payload;

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.setRestaurantClosureOverride = originalSet;
      capture.restore();
   });

   RestaurantClosureController.createRestaurantClosureOverrideController({ restaurantEl: {} });
   const payload = await capture.getCaptured().submitClosedStatus({
      entity: restaurant,
      startDate: '',
      endDate: '',
      message,
   });

   assert.deepEqual(payload, {
      restaurant,
      startDate: null,
      endDate: null,
      message,
   });
});


test('Test_CreateRestaurantClosureOverrideController_TestSuccessMessage_ExpectCatalogMessage', () => {
   const restaurant = 'Peaks';
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   RestaurantClosureController.createRestaurantClosureOverrideController({ restaurantEl: {} });
   const status = capture.getCaptured().successMessage({ restaurant });

   assert.equal(status, Strings.status.closureOverrideSaved(restaurant));
});
