import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AnimalSelectorControllerHelper } from '../../../../scripts/itinerary/selectors/animalSelectorControllerHelper.js';
import { AnimalSelectorModel } from '../../../../scripts/itinerary/selectors/animalSelector/animalSelectorModel.js';
import { AnimalSelectorRenderer } from '../../../../scripts/itinerary/selectors/animalSelector/animalSelectorRenderer.js';
import { ConfirmFragment } from '../../../../scripts/itinerary/panel/components/confirmFragment.js';
import { FormatString } from '../../../../scripts/strings/formatString.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';


test('Test_GetAnimalTitle_TestRow_ExpectModelTitle', () => {
   const original = AnimalSelectorModel.getAnimalTitleLine;
   const title = TestPlaces.animals.AFRICAN_LION;
   AnimalSelectorModel.getAnimalTitleLine = () => title;

   using cleanup = deferCleanup(() => {
      AnimalSelectorModel.getAnimalTitleLine = original;
   });

   const animalTitle = AnimalSelectorControllerHelper.getAnimalTitle({ species: title });

   assert.equal(animalTitle, title);
});


test('Test_GetAnimalItemName_TestRow_ExpectTitleAndExhibit', () => {
   const row = { species: TestPlaces.animals.CHEETAH, exhibit: TestPlaces.exhibits.AFRICA_SAVANNA };

   const itemName = AnimalSelectorControllerHelper.getAnimalItemName(row);

   assert.equal(itemName, FormatString.formatString(Strings.itinerary.selectors.animalButtonName, {
      [AnimalSelectorControllerHelper.TITLE_PARAM]: AnimalSelectorModel.getAnimalTitleLine(row),
      [AnimalSelectorControllerHelper.EXHIBIT_PARAM]: AnimalSelectorModel.getAnimalSubtitle(row),
   }));
   assert.ok(itemName.includes(row.exhibit));
});


test('Test_BuildAnimalSearchPayload_TestFlags_ExpectPayload', () => {
   const query = 'lion';
   const includeOffDisplayAnimals = true;

   const payload = AnimalSelectorControllerHelper.buildAnimalSearchPayload(
      query,
      includeOffDisplayAnimals
   );

   assert.equal(payload.query, query);
   assert.equal(payload.includeAnimals, true);
   assert.equal(payload.includeOffDisplayAnimals, includeOffDisplayAnimals);
   assert.equal(payload.forItinerary, true);
});


test('Test_ShouldConfirmOffDisplayAnimal_TestAlreadySelected_ExpectFalse', () => {
   const original = AnimalSelectorModel.isLikelyOffDisplayAnimal;
   AnimalSelectorModel.isLikelyOffDisplayAnimal = () => true;

   using cleanup = deferCleanup(() => {
      AnimalSelectorModel.isLikelyOffDisplayAnimal = original;
   });

   const shouldConfirm = AnimalSelectorControllerHelper.shouldConfirmOffDisplayAnimal({
      row: {},
      isSelected: true,
      includeOffDisplayAnimals: true,
   });

   assert.equal(shouldConfirm, false);
});


test('Test_ShouldConfirmOffDisplayAnimal_TestHiddenOffDisplay_ExpectFalse', () => {
   const original = AnimalSelectorModel.isLikelyOffDisplayAnimal;
   AnimalSelectorModel.isLikelyOffDisplayAnimal = () => true;

   using cleanup = deferCleanup(() => {
      AnimalSelectorModel.isLikelyOffDisplayAnimal = original;
   });

   const shouldConfirm = AnimalSelectorControllerHelper.shouldConfirmOffDisplayAnimal({
      row: {},
      isSelected: false,
      includeOffDisplayAnimals: false,
   });

   assert.equal(shouldConfirm, false);
});


test('Test_ShouldConfirmOffDisplayAnimal_TestAddingOffDisplay_ExpectTrue', () => {
   const original = AnimalSelectorModel.isLikelyOffDisplayAnimal;
   AnimalSelectorModel.isLikelyOffDisplayAnimal = () => true;

   using cleanup = deferCleanup(() => {
      AnimalSelectorModel.isLikelyOffDisplayAnimal = original;
   });

   const shouldConfirm = AnimalSelectorControllerHelper.shouldConfirmOffDisplayAnimal({
      row: {},
      isSelected: false,
      includeOffDisplayAnimals: true,
   });

   assert.equal(shouldConfirm, true);
});


test('Test_PromptForOffDisplayAnimalSelection_TestRow_ExpectConfirmPopup', () => {
   const calls = [];
   const originalShow = ConfirmFragment.showItineraryConfirmPopup;
   const originalMessage = AnimalSelectorModel.buildOffDisplayWarningMessage;
   const message = 'May be off display';
   const proceed = () => {};
   ConfirmFragment.showItineraryConfirmPopup = (args) => { calls.push(args); };
   AnimalSelectorModel.buildOffDisplayWarningMessage = () => message;

   using cleanup = deferCleanup(() => {
      ConfirmFragment.showItineraryConfirmPopup = originalShow;
      AnimalSelectorModel.buildOffDisplayWarningMessage = originalMessage;
   });

   AnimalSelectorControllerHelper.promptForOffDisplayAnimalSelection({ species: 'Lion' }, proceed);

   assert.equal(calls.length, 1);
   assert.equal(calls.at(Position.FIRST).title, Strings.itinerary.confirmation.animalMayBeOffDisplay);
   assert.equal(calls.at(Position.FIRST).message, message);
   assert.equal(calls.at(Position.FIRST).confirmText, Strings.itinerary.actions.add);
   assert.equal(calls.at(Position.FIRST).cancelText, Strings.itinerary.actions.cancel);
   assert.equal(calls.at(Position.FIRST).onConfirm, proceed);
});


test('Test_RenderOffDisplayAnimalControls_TestArgs_ExpectRenderer', () => {
   const calls = [];
   const original = AnimalSelectorRenderer.renderIncludeOffDisplayToggle;
   AnimalSelectorRenderer.renderIncludeOffDisplayToggle = (args) => { calls.push(args); };
   const bodyEl = { id: 'body' };
   const rerunSearch = () => {};
   const onChange = () => {};

   using cleanup = deferCleanup(() => {
      AnimalSelectorRenderer.renderIncludeOffDisplayToggle = original;
   });

   AnimalSelectorControllerHelper.renderOffDisplayAnimalControls({ bodyEl, rerunSearch, onChange });

   assert.deepEqual(calls.at(Position.FIRST), { bodyEl, rerunSearch, onChange });
});
