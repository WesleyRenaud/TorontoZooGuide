import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { AssetKeyNormalizer } from '../../../../../scripts/assets/assetKeyNormalizer.js';
import { ScheduledOccurrencePresenter } from '../../../../../scripts/itinerary/scheduledOccurrencePresenter.js';
import { ScheduledOccurrenceTimeModel } from '../../../../../scripts/itinerary/scheduledOccurrenceTimeModel.js';
import { GuardiansTalkScheduleItemKey } from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import { GuardiansTalkSelectorModel } from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';


const talkRow = {
   name: TestPlaces.animals.AMUR_TIGER,
   location: 'Eurasia',
   start_time: ZooClockTimeHelper.displayString(11, 0),
   end_time: ZooClockTimeHelper.displayString(11, 20),
};


test('Test_GetGuardiansTalkName_TestRow_ExpectName', () => {
   const name = GuardiansTalkSelectorModel.getGuardiansTalkName(talkRow);

   assert.equal(name, talkRow.name);
});


test('Test_GetGuardiansTalkName_TestMissing_ExpectEmpty', () => {
   const row = {};

   const name = GuardiansTalkSelectorModel.getGuardiansTalkName(row);

   assert.equal(name, '');
});


test('Test_GetGuardiansTalkLocation_TestRow_ExpectLocation', () => {
   const location = GuardiansTalkSelectorModel.getGuardiansTalkLocation(talkRow);

   assert.equal(location, talkRow.location);
});


test('Test_GetGuardiansTalkLocation_TestMissing_ExpectEmpty', () => {
   const row = {};

   const location = GuardiansTalkSelectorModel.getGuardiansTalkLocation(row);

   assert.equal(location, '');
});


test('Test_GetGuardiansTalkId_TestRow_ExpectWireKey', () => {
   const talkId = GuardiansTalkSelectorModel.getGuardiansTalkId(talkRow);

   assert.equal(talkId, GuardiansTalkScheduleItemKey.fromRow(talkRow).toWire());
});


test('Test_GetGuardiansTalkId_TestMissingStart_ExpectEmpty', () => {
   const name = 'Talk';
   const row = { name };

   const talkId = GuardiansTalkSelectorModel.getGuardiansTalkId(row);

   assert.equal(talkId, '');
});


test('Test_GetGuardiansTalkSubtitle_TestRow_ExpectLocation', () => {
   const subtitle = GuardiansTalkSelectorModel.getGuardiansTalkSubtitle(talkRow);

   assert.equal(
      subtitle,
      ScheduledOccurrencePresenter.buildOccurrenceSubtitle({
         primaryValue: talkRow.location,
         timeRange: ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange(talkRow),
      })
   );
});


test('Test_BuildGuardiansTalkSelectionFields_TestRow_ExpectFields', () => {
   const fields = GuardiansTalkSelectorModel.buildGuardiansTalkSelectionFields(talkRow);

   assert.equal(fields.location, talkRow.location);
   assert.equal(fields.start_time, talkRow.start_time);
   assert.equal(fields.end_time, talkRow.end_time);
});


test('Test_ReadGuardiansTalkStoredFields_TestRow_ExpectFields', () => {
   const fields = GuardiansTalkSelectorModel.readGuardiansTalkStoredFields(talkRow);

   assert.equal(fields.location, talkRow.location);
   assert.equal(fields.start_time, talkRow.start_time);
   assert.equal(fields.end_time, talkRow.end_time);
});


test('Test_BuildGuardiansTalkImageSrc_TestName_ExpectDetailPath', () => {
   const imageSrc = GuardiansTalkSelectorModel.buildGuardiansTalkImageSrc(talkRow);

   assert.equal(
      imageSrc,
      `../images/details/guardians-talks/${AssetKeyNormalizer.normalize(talkRow.location)}/${AssetKeyNormalizer.normalize(talkRow.name)}.png`
   );
});
