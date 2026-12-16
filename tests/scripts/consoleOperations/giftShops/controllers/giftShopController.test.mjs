import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { EntityClosedFormController } from '../../../../../scripts/consoleOperations/forms/entityClosedFormController.js';
import { GiftShopController } from '../../../../../scripts/consoleOperations/giftShops/controllers/giftShopController.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';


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


test('Test_CreateGiftShopClosedController_TestWiring_ExpectLoadOptions', () => {
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   GiftShopController.createGiftShopClosedController({ giftShopEl: {} });

   assert.equal(capture.getCaptured().loadOptions, ConsoleOptionsLoader.loadGiftShops);
});


test('Test_CreateGiftShopClosedController_TestSubmitClosedStatus_ExpectPayload', async () => {
   const giftShop = TestPlaces.giftShops.ZOOTIQUE;
   const message = 'x';
   const capture = _captureClosedForm();
   const originalSet = ConsoleOperationsClient.setGiftShopClosed;
   ConsoleOperationsClient.setGiftShopClosed = async (payload) => payload;

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.setGiftShopClosed = originalSet;
      capture.restore();
   });

   GiftShopController.createGiftShopClosedController({ giftShopEl: {} });
   const payload = await capture.getCaptured().submitClosedStatus({
      entity: giftShop,
      startDate: '',
      endDate: '',
      message,
   });

   assert.deepEqual(payload, {
      giftShop,
      startDate: null,
      endDate: null,
      message,
   });
});


test('Test_CreateGiftShopClosedController_TestSuccessMessage_ExpectCatalogMessage', () => {
   const giftShop = TestPlaces.giftShops.ZOOTIQUE;
   const capture = _captureClosedForm();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   GiftShopController.createGiftShopClosedController({ giftShopEl: {} });
   const status = capture.getCaptured().successMessage({ gift_shop: giftShop });

   assert.equal(status, Strings.status.closed(giftShop));
});


test('Test_CreateGiftShopClosedForSeasonController_TestSubmit_ExpectSeasonPayload', async (t) => {
   const giftShop = TestPlaces.giftShops.ZOOTIQUE;
   const startDate = VisitDateValidator.isoDateString(2026, 11, 2);
   const original = EntityClosedFormController.createEntityClosedFormController;
   const originalSet = ConsoleOperationsClient.setGiftShopClosedForSeason;
   let captured;
   EntityClosedFormController.createEntityClosedFormController = (options) => {
      captured = options;
      return { created: true };
   };
   ConsoleOperationsClient.setGiftShopClosedForSeason = async (payload) => payload;
   t.after(() => {
      EntityClosedFormController.createEntityClosedFormController = original;
      ConsoleOperationsClient.setGiftShopClosedForSeason = originalSet;
   });

   GiftShopController.createGiftShopClosedForSeasonController({ giftShopEl: { id: 'g' } });
   const payload = await captured.submitClosedStatus({
      entity: giftShop,
      startDate,
      endDate: '',
      message: '',
   });

   assert.deepEqual(payload, {
      giftShop,
      startDate,
      endDate: null,
      message: '',
   });
   assert.equal(
      captured.successMessage({ gift_shop: giftShop }),
      Strings.status.closedForSeason(giftShop),
   );
   assert.equal(captured.loadOptions, ConsoleOptionsLoader.loadGiftShops);
});


test('Test_CreateGiftShopOpenForSeasonController_TestSubmit_ExpectSeasonList', async (t) => {
   const giftShop = TestPlaces.giftShops.ZOOTIQUE;
   const { EntityOpenFormController } = await import(
      '../../../../../scripts/consoleOperations/forms/entityOpenFormController.js'
   );
   const original = EntityOpenFormController.createEntityOpenFormController;
   const originalSet = ConsoleOperationsClient.setGiftShopOpenForSeason;
   let captured;
   EntityOpenFormController.createEntityOpenFormController = (options) => {
      captured = options;
      return { created: true };
   };
   ConsoleOperationsClient.setGiftShopOpenForSeason = async (payload) => payload;
   t.after(() => {
      EntityOpenFormController.createEntityOpenFormController = original;
      ConsoleOperationsClient.setGiftShopOpenForSeason = originalSet;
   });

   GiftShopController.createGiftShopOpenForSeasonController({ giftShopEl: { id: 'g' } });
   const payload = await captured.submitOpenStatus({ entity: giftShop });

   assert.deepEqual(payload, { giftShop });
   assert.equal(captured.loadOptions, ConsoleOptionsLoader.loadClosedForSeasonGiftShops);
   assert.equal(
      captured.successMessage({ gift_shop: giftShop }),
      Strings.status.openForSeason(giftShop),
   );
});
