import assert from 'node:assert/strict';
import test from 'node:test';

import { ClosedExhibitFragment } from '../../../scripts/map/closedExhibitFragment.js';
import { ClosedExhibitOverlayHelper } from '../../../scripts/map/closedExhibitOverlayHelper.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';

const africanRainforest = 'african-rainforest';
const malayanWoods = 'malayan-woods';


test('Test_SetClosedExhibitOverlaysVisible_TestKeys_ExpectHideAndShow', () => {
   const calls = [];
   const overlays = ['overlay'];
   const originalGet = ClosedExhibitOverlayHelper.getClosedExhibitOverlays;
   const originalNormalize = ClosedExhibitOverlayHelper.normalizeClosedExhibitKeys;
   const originalHide = ClosedExhibitOverlayHelper.hideClosedExhibitOverlays;
   const originalShow = ClosedExhibitOverlayHelper.showClosedExhibitOverlay;

   ClosedExhibitOverlayHelper.getClosedExhibitOverlays = () => overlays;
   ClosedExhibitOverlayHelper.normalizeClosedExhibitKeys = (values) => values;
   ClosedExhibitOverlayHelper.hideClosedExhibitOverlays = (hiddenOverlays) => {
      calls.push(['hide', hiddenOverlays]);
   };
   ClosedExhibitOverlayHelper.showClosedExhibitOverlay = (key) => {
      calls.push(['show', key]);
   };

   using cleanup = deferCleanup(() => {
      ClosedExhibitOverlayHelper.getClosedExhibitOverlays = originalGet;
      ClosedExhibitOverlayHelper.normalizeClosedExhibitKeys = originalNormalize;
      ClosedExhibitOverlayHelper.hideClosedExhibitOverlays = originalHide;
      ClosedExhibitOverlayHelper.showClosedExhibitOverlay = originalShow;
   });

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible([africanRainforest, malayanWoods]);

   assert.deepEqual(calls, [
      ['hide', overlays],
      ['show', africanRainforest],
      ['show', malayanWoods],
   ]);
});


test('Test_FetchClosedExhibits_TestMissingFetch_ExpectEmpty', async () => {
   const keys = await ClosedExhibitFragment.fetchClosedExhibits({}, {});

   assert.deepEqual(keys, []);
});


test('Test_FetchClosedExhibits_TestFetchKeys_ExpectReturned', async () => {
   const keys = await ClosedExhibitFragment.fetchClosedExhibits({
      closedExhibit: {
         fetch: async () => [africanRainforest, malayanWoods],
      },
   }, { day: 1 });

   assert.deepEqual(keys, [africanRainforest, malayanWoods]);
});
