import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AssetKeyNormalizer } from '../../../../scripts/assets/assetKeyNormalizer.js';
import { VisitWindowOverflowView } from '../../../../scripts/itinerary/panel/visitWindowOverflowView.js';
import { ItemButtonName } from '../../../../scripts/shared/itemButtonName.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { ItinerarySaveIssueItemType } from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { ItineraryVisitWindowOverflowEnd } from '../../../../scripts/shared/enums/itineraryVisitWindowOverflowEnd.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';


const talkItem = {
   name: TestPlaces.animals.AFRICAN_LION,
   location: TestPlaces.exhibits.AFRICA_SAVANNA,
   item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
   start_time: ZooClockTimeHelper.displayString(10, 0),
   end_time: ZooClockTimeHelper.displayString(10, 30),
   overflow_end: ItineraryVisitWindowOverflowEnd.ARRIVAL,
};

installDomTestHooks();


test('Test_BuildItemImageSrc_TestTalk_ExpectPath', () => {
   const src = VisitWindowOverflowView.buildItemImageSrc(talkItem);

   assert.equal(
      src,
      `images/details/guardians-talks/${AssetKeyNormalizer.normalize(talkItem.location)}/${AssetKeyNormalizer.normalize(talkItem.name)}.png`
   );
});


test('Test_CreateContent_TestOverflowItems_ExpectKeptByDefault', () => {
   const issues = [
      {
         type: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
         items: [talkItem],
      },
   ];

   const { content, getKeptItems } = VisitWindowOverflowView.createContent(issues);

   assert.equal(
      content.querySelector('.itin-save-issue-conflict-message').textContent,
      Strings.itinerary.confirmation.visitWindowOverflowMessage
   );
   assert.match(
      content.textContent,
      new RegExp(Strings.itinerary.confirmation.visitWindowOverflowArrivalEnd)
   );
   assert.deepEqual(getKeptItems(), [
      {
         name: talkItem.name,
         item_type: talkItem.item_type,
         start_time: talkItem.start_time,
      },
   ]);
});


test('Test_CreateContent_TestToggleKeep_ExpectDropped', () => {
   const issues = [
      {
         type: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
         items: [talkItem],
      },
   ];
   const { content, getKeptItems } = VisitWindowOverflowView.createContent(issues);
   const button = content.querySelector('.itin-save-issue-select-btn');
   const nameBeforeToggle = button.getAttribute('aria-label');

   button.click();

   assert.deepEqual(getKeptItems(), []);
   assert.equal(button.textContent, Strings.itinerary.actions.addSymbol);
   assert.equal(button.getAttribute('aria-pressed'), 'false');
   assert.equal(button.getAttribute('aria-label'), nameBeforeToggle);
});


test('Test_CreateContent_TestKeepButton_ExpectAriaWithItemName', () => {
   const issues = [
      {
         type: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
         items: [talkItem],
      },
   ];

   const { content } = VisitWindowOverflowView.createContent(issues);
   const keepButton = content.querySelector('.itin-save-issue-select-btn');

   assert.equal(
      keepButton.getAttribute('aria-label'),
      ItemButtonName.fromTemplate(Strings.itinerary.aria.keepInItinerary, talkItem.name)
   );
   assert.equal(keepButton.getAttribute('aria-pressed'), 'true');
});


test('Test_OverflowEndLabel_TestBoth_ExpectBothCopy', () => {
   const item = {
      overflow_end: ItineraryVisitWindowOverflowEnd.BOTH,
   };

   const label = VisitWindowOverflowView.overflowEndLabel(item);

   assert.equal(label, Strings.itinerary.confirmation.visitWindowOverflowBothEnds);
});


test('Test_OverflowEndLabel_TestDeparture_ExpectDepartureCopy', () => {
   const item = {
      overflow_end: ItineraryVisitWindowOverflowEnd.DEPARTURE,
   };

   const label = VisitWindowOverflowView.overflowEndLabel(item);

   assert.equal(label, Strings.itinerary.confirmation.visitWindowOverflowDepartureEnd);
});


test('Test_OverflowEndLabel_TestUnknown_ExpectEmpty', () => {
   const item = {};

   const label = VisitWindowOverflowView.overflowEndLabel(item);

   assert.equal(label, '');
});


test('Test_ImageDirectoryForItem_TestAttraction_ExpectAttractions', () => {
   const item = {
      item_type: ItinerarySaveIssueItemType.ATTRACTION,
   };

   const directory = VisitWindowOverflowView.imageDirectoryForItem(item);

   assert.equal(directory, 'attractions');
   assert.equal(
      VisitWindowOverflowView.buildItemImageSrc({ ...item, name: 'Carousel' }),
      'images/details/attractions/carousel.png'
   );
});


test('Test_ImageDirectoryForItem_TestWildEncounter_ExpectWildEncounters', () => {
   const item = {
      item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
   };

   const directory = VisitWindowOverflowView.imageDirectoryForItem(item);

   assert.equal(directory, 'wild-encounters');
});


test('Test_CreateContent_TestToggleKeepTwice_ExpectAriaPressedRestored', () => {
   const issues = [
      {
         type: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
         items: [talkItem],
      },
   ];
   const { content } = VisitWindowOverflowView.createContent(issues);
   const button = content.querySelector('.itin-save-issue-select-btn');

   button.click();
   const pressedAfterDrop = button.getAttribute('aria-pressed');
   button.click();

   assert.equal(pressedAfterDrop, 'false');
   assert.equal(button.getAttribute('aria-pressed'), 'true');
});
