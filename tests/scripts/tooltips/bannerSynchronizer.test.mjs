import assert from 'node:assert/strict';
import test from 'node:test';

import { Position } from '../../../scripts/shared/enums/position.js';
import { BannerSynchronizer } from '../../../scripts/tooltips/bannerSynchronizer.js';

const CLOSED_TODAY = 'Closed today';

function _createBanner() {
   return {
      hides: 0,
      syncs: [],
      hide() {
         this.hides += 1;
      },
      sync(item) {
         this.syncs.push(item);
      },
      focusables: [],
      getFocusableElements() {
         return this.focusables;
      },
      text: '',
      getText() {
         return this.text;
      },
      setOnDismiss(handler) {
         this.onDismiss = handler;
      },
   };
}


test('Test_CreateTooltipBannerSync_TestRestaurant_ExpectActiveBannerSynced', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   const restroom = _createBanner();
   const giftShop = _createBanner();
   const attraction = _createBanner();
   const drinkingFountain = _createBanner();
   const item = { type: 'restaurant', name: 'Peaks' };
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
      restroomMessageBanner: restroom,
      giftShopClosedBanner: giftShop,
      attractionClosedBanner: attraction,
      drinkingFountainClosedBanner: drinkingFountain,
   });

   syncer.sync(item);

   assert.equal(restaurant.syncs.length, Position.SECOND);
   assert.deepEqual(restaurant.syncs.at(Position.FIRST), item);
   assert.equal(animal.hides, Position.SECOND);
   assert.equal(giftShop.hides, Position.SECOND);
});


test('Test_CreateTooltipBannerSync_TestHideAll_ExpectHidden', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   const restroom = _createBanner();
   const giftShop = _createBanner();
   const attraction = _createBanner();
   const drinkingFountain = _createBanner();
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
      restroomMessageBanner: restroom,
      giftShopClosedBanner: giftShop,
      attractionClosedBanner: attraction,
      drinkingFountainClosedBanner: drinkingFountain,
   });
   syncer.sync({ type: 'restaurant', name: 'Peaks' });

   syncer.hideAll();

   assert.equal(restaurant.hides, 2);
});


test('Test_CreateTooltipBannerSync_TestUnknown_ExpectNoAttractionSync', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   const restroom = _createBanner();
   const giftShop = _createBanner();
   const attraction = _createBanner();
   const drinkingFountain = _createBanner();
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
      restroomMessageBanner: restroom,
      giftShopClosedBanner: giftShop,
      attractionClosedBanner: attraction,
      drinkingFountainClosedBanner: drinkingFountain,
   });

   syncer.sync({ type: 'unknown' });

   assert.equal(attraction.syncs.length, 0);
});


test('Test_CreateTooltipBannerSync_TestOnDismiss_ExpectPassedToEveryBanner', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   const onDismiss = () => {};

   BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
      onDismiss,
   });

   assert.equal(animal.onDismiss, onDismiss);
   assert.equal(restaurant.onDismiss, onDismiss);
});


test('Test_CreateTooltipBannerSync_TestFocusableElements_ExpectShownBannerOnly', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   const closeButton = {};
   restaurant.focusables = [closeButton];
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
   });

   assert.deepEqual(syncer.getFocusableElements(), []);

   syncer.sync({ type: 'restaurant' });
   assert.deepEqual(syncer.getFocusableElements(), [closeButton]);

   syncer.hideAll();
   assert.deepEqual(syncer.getFocusableElements(), []);
});


test('Test_CreateTooltipBannerSync_TestNotice_ExpectShownBannerTextOnly', () => {
   const animal = _createBanner();
   const restaurant = _createBanner();
   restaurant.text = CLOSED_TODAY;
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: animal,
      restaurantClosedBanner: restaurant,
   });

   assert.equal(syncer.getNotice(), '');

   syncer.sync({ type: 'restaurant' });
   assert.equal(syncer.getNotice(), CLOSED_TODAY);

   syncer.hideAll();
   assert.equal(syncer.getNotice(), '');
});


test('Test_CreateTooltipBannerSync_TestBannerWithoutGetText_ExpectEmptyNotice', () => {
   const syncer = BannerSynchronizer.createTooltipBannerSync({
      offDisplayBanner: { sync() {}, hide() {} },
   });

   syncer.sync({ type: 'animal' });

   assert.equal(syncer.getNotice(), '');
});
