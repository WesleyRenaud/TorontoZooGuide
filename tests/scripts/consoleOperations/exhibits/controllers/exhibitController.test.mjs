import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { EntityClosedFormController } from '../../../../../scripts/consoleOperations/forms/entityClosedFormController.js';
import { ExhibitController } from '../../../../../scripts/consoleOperations/exhibits/controllers/exhibitController.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO;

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


test('Test_CreateExhibitClosedController_TestWiring_ExpectLoadOptions', () => {
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   ExhibitController.createExhibitClosedController({ exhibitEl: { id: 'e' } });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadExhibits);
});


test('Test_CreateExhibitClosedController_TestSubmitClosedStatus_ExpectPayload', async () => {
   const exhibit = 'Savanna';
   const message = 'Maintenance';
   const capture = _captureClosedForm();
   const originalSet = ConsoleOperationsClient.setExhibitClosed;
   ConsoleOperationsClient.setExhibitClosed = async (payload) => payload;

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.setExhibitClosed = originalSet;
      capture.restore();
   });

   ExhibitController.createExhibitClosedController({ exhibitEl: { id: 'e' } });
   const payload = await capture.getCaptured().submitClosedStatus({
      entity: exhibit,
      startDate: '',
      endDate: '',
      message,
   });

   assert.deepEqual(payload, {
      exhibit,
      startDate: null,
      endDate: null,
      message,
      isClosedForSeason: false,
   });
});


test('Test_CreateExhibitClosedController_TestSuccessMessage_ExpectCatalogMessage', () => {
   const exhibit = 'Savanna';
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   ExhibitController.createExhibitClosedController({ exhibitEl: { id: 'e' } });
   const status = capture.getCaptured().successMessage({ exhibit });

   assert.equal(status, Strings.status.closed(exhibit));
});


test('Test_CreateExhibitClosedForSeasonController_TestWiring_ExpectLoadOptions', (t) => {
   const capture = _captureClosedForm();
   t.after(capture.restore);

   ExhibitController.createExhibitClosedForSeasonController({ exhibitEl: { id: 'e' } });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadExhibits);
});


test('Test_CreateExhibitClosedForSeasonController_TestSubmitClosedStatus_ExpectSeasonPayload', async (t) => {
   const exhibit = KIDS_ZOO;
   const startDate = VisitDateValidator.isoDateString(2026, 10, 19);
   const capture = _captureClosedForm();
   const originalSet = ConsoleOperationsClient.setExhibitClosed;
   ConsoleOperationsClient.setExhibitClosed = async (payload) => payload;
   t.after(() => {
      ConsoleOperationsClient.setExhibitClosed = originalSet;
      capture.restore();
   });
   ExhibitController.createExhibitClosedForSeasonController({ exhibitEl: { id: 'e' } });

   const payload = await capture.getCaptured().submitClosedStatus({
      entity: exhibit,
      startDate,
      endDate: '',
      message: '',
   });

   assert.deepEqual(payload, {
      exhibit,
      startDate,
      endDate: null,
      message: '',
      isClosedForSeason: true,
   });
});


test('Test_CreateExhibitClosedForSeasonController_TestSuccessMessage_ExpectSeasonMessage', (t) => {
   const exhibit = KIDS_ZOO;
   const capture = _captureClosedForm();
   t.after(capture.restore);
   ExhibitController.createExhibitClosedForSeasonController({ exhibitEl: { id: 'e' } });

   const status = capture.getCaptured().successMessage({ exhibit });

   assert.equal(status, Strings.status.closedForSeason(exhibit));
});
