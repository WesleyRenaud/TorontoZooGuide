import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ExhibitOpenController } from '../../../../../scripts/consoleOperations/exhibits/controllers/exhibitOpenController.js';
import { EntityOpenFormController } from '../../../../../scripts/consoleOperations/forms/entityOpenFormController.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO;

function _captureOpenForm() {
   const original = EntityOpenFormController.createEntityOpenFormController;
   let captured;
   EntityOpenFormController.createEntityOpenFormController = (options) => {
      captured = options;
      return { created: true };
   };
   return {
      getCaptured: () => captured,
      restore: () => {
         EntityOpenFormController.createEntityOpenFormController = original;
      },
   };
}


test('Test_CreateExhibitOpenController_TestWiring_ExpectLoadOptions', () => {
   const capture = _captureOpenForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   ExhibitOpenController.createExhibitOpenController({ exhibitEl: { id: 'exhibit' } });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadClosedExhibits);
   assert.equal(capture.getCaptured().entityLabel, Strings.entityLabels.exhibit);
});


test('Test_CreateExhibitOpenController_TestSubmitOpenStatus_ExpectPayload', async () => {
   const exhibit = 'Savanna';
   const startDate = VisitDateValidator.isoDateString(2026, 6, 1);
   const capture = _captureOpenForm();
   const originalSet = ConsoleOperationsClient.setExhibitOpen;
   ConsoleOperationsClient.setExhibitOpen = async (payload) => payload;

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.setExhibitOpen = originalSet;
      capture.restore();
   });

   ExhibitOpenController.createExhibitOpenController({ exhibitEl: { id: 'exhibit' } });
   const payload = await capture.getCaptured().submitOpenStatus({
      entity: exhibit,
      startDate,
      endDate: '',
   });

   assert.deepEqual(payload, {
      exhibit,
      startDate,
      endDate: null,
   });
});


test('Test_CreateExhibitOpenController_TestSuccessMessage_ExpectCatalogMessage', () => {
   const exhibit = 'Savanna';
   const capture = _captureOpenForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   ExhibitOpenController.createExhibitOpenController({ exhibitEl: { id: 'exhibit' } });
   const message = capture.getCaptured().successMessage({ exhibit });

   assert.equal(message, Strings.status.explicitlyOpen(exhibit));
});


test('Test_CreateExhibitOpenForSeasonController_TestWiring_ExpectSeasonLoadOptions', (t) => {
   const capture = _captureOpenForm();
   t.after(capture.restore);

   ExhibitOpenController.createExhibitOpenForSeasonController({ exhibitEl: { id: 'exhibit' } });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadClosedForSeasonExhibits);
   assert.equal(capture.getCaptured().entityLabel, Strings.entityLabels.exhibit);
});


test('Test_CreateExhibitOpenForSeasonController_TestSubmitOpenStatus_ExpectPayload', async (t) => {
   const exhibit = KIDS_ZOO;
   const startDate = VisitDateValidator.isoDateString(2027, 4, 9);
   const capture = _captureOpenForm();
   const originalSet = ConsoleOperationsClient.setExhibitOpen;
   ConsoleOperationsClient.setExhibitOpen = async (payload) => payload;
   t.after(() => {
      ConsoleOperationsClient.setExhibitOpen = originalSet;
      capture.restore();
   });
   ExhibitOpenController.createExhibitOpenForSeasonController({ exhibitEl: { id: 'exhibit' } });

   const payload = await capture.getCaptured().submitOpenStatus({
      entity: exhibit,
      startDate,
      endDate: '',
   });

   assert.deepEqual(payload, {
      exhibit,
      startDate,
      endDate: null,
   });
});


test('Test_CreateExhibitOpenForSeasonController_TestSuccessMessage_ExpectSeasonMessage', (t) => {
   const exhibit = KIDS_ZOO;
   const capture = _captureOpenForm();
   t.after(capture.restore);
   ExhibitOpenController.createExhibitOpenForSeasonController({ exhibitEl: { id: 'exhibit' } });

   const message = capture.getCaptured().successMessage({ exhibit });

   assert.equal(message, Strings.status.openForSeason(exhibit));
});
