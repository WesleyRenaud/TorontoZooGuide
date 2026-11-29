import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { EntityClosedFormController } from '../../../../../scripts/consoleOperations/forms/entityClosedFormController.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { RestroomClosedController } from '../../../../../scripts/consoleOperations/restrooms/controllers/restroomClosedController.js';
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


test('Test_CreateRestroomClosedController_TestWiring_ExpectLoadOptions', () => {
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   RestroomClosedController.createRestroomClosedController({ restroomEl: {} });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadRestrooms);
});


test('Test_CreateRestroomClosedController_TestSubmitClosedStatus_ExpectPayload', async () => {
   const restroom = 'RR1';
   const message = 'm';
   const capture = _captureClosedForm();
   const originalSet = ConsoleOperationsClient.setRestroomClosed;
   ConsoleOperationsClient.setRestroomClosed = async (payload) => payload;

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.setRestroomClosed = originalSet;
      capture.restore();
   });

   RestroomClosedController.createRestroomClosedController({ restroomEl: {} });
   const payload = await capture.getCaptured().submitClosedStatus({
      entity: restroom,
      startDate: '',
      endDate: '',
      message,
   });

   assert.deepEqual(payload, {
      restroom,
      startDate: null,
      endDate: null,
      message,
   });
});


test('Test_CreateRestroomClosedController_TestSuccessMessage_ExpectCatalogMessage', () => {
   const restroom = 'RR1';
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   RestroomClosedController.createRestroomClosedController({ restroomEl: {} });
   const status = capture.getCaptured().successMessage({ restroom });

   assert.equal(status, Strings.status.closed(restroom));
});
