import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItemButtonName } from '../../../scripts/shared/itemButtonName.js';
import { FormatString } from '../../../scripts/strings/formatString.js';
import { Strings } from '../../../scripts/strings.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

test('Test_FromTemplate_TestItemName_ExpectNameInPlaceholder', () => {
   const template = Strings.itinerary.aria.addToItinerary;
   const itemName = AFRICAN_LION;

   const result = ItemButtonName.fromTemplate(template, itemName);

   assert.equal(result, FormatString.formatString(template, {
      [ItemButtonName.NAME_PARAM]: itemName,
   }));
   assert.ok(result.includes(itemName));
});


test('Test_FromTemplate_TestPaddedName_ExpectTrimmedName', () => {
   const template = Strings.itinerary.aria.addToItinerary;
   const itemName = AFRICAN_LION;

   const result = ItemButtonName.fromTemplate(template, `  ${itemName}  `);

   assert.equal(result, ItemButtonName.fromTemplate(template, itemName));
});


test('Test_FromLabel_TestItemName_ExpectLabelThenName', () => {
   const label = Strings.itinerary.dayPlanner.remove;
   const itemName = AFRICAN_LION;

   const result = ItemButtonName.fromLabel(label, itemName);

   assert.equal(result, FormatString.formatString(Strings.common.itemButtonName, {
      [ItemButtonName.LABEL_PARAM]: label,
      [ItemButtonName.NAME_PARAM]: itemName,
   }));
   assert.ok(result.startsWith(label));
   assert.ok(result.includes(itemName));
});


test('Test_FromLabel_TestBlankName_ExpectLabelOnly', () => {
   const label = Strings.itinerary.dayPlanner.remove;

   const result = ItemButtonName.fromLabel(label, '  ');

   assert.equal(result, label);
});


test('Test_FromLabel_TestMissingName_ExpectLabelOnly', () => {
   const label = Strings.itinerary.dayPlanner.remove;

   const result = ItemButtonName.fromLabel(label, undefined);

   assert.equal(result, label);
});
