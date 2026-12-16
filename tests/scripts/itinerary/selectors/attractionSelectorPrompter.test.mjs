import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AttractionSelectorPrompter } from '../../../../scripts/itinerary/selectors/attractionSelectorPrompter.js';
import { AttractionSelectorModel } from '../../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { ConfirmFragment } from '../../../../scripts/itinerary/panel/components/confirmFragment.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';


test('Test_PromptForClosedAttractionSelection_TestRow_ExpectPopup', () => {
   const calls = [];
   const originalShow = ConfirmFragment.showItineraryConfirmPopup;
   const originalMessage = AttractionSelectorModel.buildClosedAttractionMessage;
   const message = 'May be closed';
   const proceed = () => {};
   ConfirmFragment.showItineraryConfirmPopup = (args) => { calls.push(args); };
   AttractionSelectorModel.buildClosedAttractionMessage = () => message;

   using cleanup = deferCleanup(() => {
      ConfirmFragment.showItineraryConfirmPopup = originalShow;
      AttractionSelectorModel.buildClosedAttractionMessage = originalMessage;
   });

   AttractionSelectorPrompter.promptForClosedAttractionSelection({ name: 'Carousel' }, proceed);

   assert.equal(calls.at(Position.FIRST).title, Strings.itinerary.confirmation.attractionMayBeClosed);
   assert.equal(calls.at(Position.FIRST).message, message);
   assert.equal(calls.at(Position.FIRST).onConfirm, proceed);
});


test('Test_PromptForAlsoTransportationAttractionSelection_TestRow_ExpectPopup', () => {
   const calls = [];
   const originalShow = ConfirmFragment.showItineraryConfirmPopup;
   const originalMessage = AttractionSelectorModel.buildAlsoTransportationAttractionMessage;
   const message = 'Also transportation';
   ConfirmFragment.showItineraryConfirmPopup = (args) => { calls.push(args); };
   AttractionSelectorModel.buildAlsoTransportationAttractionMessage = () => message;

   using cleanup = deferCleanup(() => {
      ConfirmFragment.showItineraryConfirmPopup = originalShow;
      AttractionSelectorModel.buildAlsoTransportationAttractionMessage = originalMessage;
   });

   AttractionSelectorPrompter.promptForAlsoTransportationAttractionSelection({ name: TestPlaces.transportation.ZOOMMOBILE }, () => {});

   assert.equal(
      calls.at(Position.FIRST).title,
      Strings.itinerary.confirmation.attractionAlsoTransportationTitle
   );
   assert.equal(calls.at(Position.FIRST).message, message);
});
