import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AssetKeyNormalizer } from '../../../../scripts/assets/assetKeyNormalizer.js';
import { DayPlannerScheduleController } from '../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { RowPresentationHelper } from '../../../../scripts/itinerary/panel/rowPresentationHelper.js';
import { RowPresenter } from '../../../../scripts/itinerary/panel/rowPresenter.js';
import { StepRounder } from '../../../../scripts/shared/stepRounder.js';
import { ScheduledOccurrenceTimeModel } from '../../../../scripts/itinerary/scheduledOccurrenceTimeModel.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


test('Test_BuildImageSrc_TestParts_ExpectPath', () => {
   const directory = 'animals';
   const exhibit = 'African Savanna';
   const species = AFRICAN_LION;

   const src = RowPresenter.buildImageSrc(directory, exhibit, species);

   assert.equal(
      src,
      `images/details/${[directory, exhibit, species].map((part) => AssetKeyNormalizer.normalize(part)).join('/')}.png`
   );
});


test('Test_BuildImageSrc_TestBlankPart_ExpectNull', () => {
   const directory = 'animals';
   const exhibit = '';
   const species = AFRICAN_LION;

   const src = RowPresenter.buildImageSrc(directory, exhibit, species);

   assert.equal(src, null);
});


test('Test_BuildFieldLine_TestValue_ExpectLabeled', () => {
   const label = 'Exhibit';
   const value = 'African Rainforest';

   const line = RowPresenter.buildFieldLine(label, value);

   assert.equal(line, Strings.format.labeledValue(label, value));
});


test('Test_BuildFieldLine_TestBlank_ExpectEmpty', () => {
   const label = 'Exhibit';
   const value = '';

   const line = RowPresenter.buildFieldLine(label, value);

   assert.equal(line, value);
});


test('Test_BuildScheduledTimeFieldLine_TestItem_ExpectTimeLine', () => {
   const original = ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange;
   const timeRange = `${ZooClockTimeHelper.displayString(11, 0)} - ${ZooClockTimeHelper.displayString(12, 0)}`;
   ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange = () => timeRange;

   using cleanup = deferCleanup(() => {
      ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange = original;
   });

   const line = RowPresenter.buildScheduledTimeFieldLine({ start_time: ZooClockTimeHelper.displayString(11, 0) });

   assert.equal(line, RowPresentationHelper.buildTimeFieldLine(timeRange));
});


test('Test_BuildApproximateStartTimeFieldLine_TestStartTime_ExpectRounded', () => {
   const originalParse = DayPlannerScheduleController.parseClockTimeMinutes;
   const originalFormat = DayPlannerScheduleController.formatMinutesAsClockTime;
   const startMinutes = 602;
   const roundedMinutes = StepRounder.roundToStep(startMinutes, 5);
   DayPlannerScheduleController.parseClockTimeMinutes = (value) => (
      value ? startMinutes : Number.NaN
   );
   DayPlannerScheduleController.formatMinutesAsClockTime = (minutes) => `m${minutes}`;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.parseClockTimeMinutes = originalParse;
      DayPlannerScheduleController.formatMinutesAsClockTime = originalFormat;
   });

   const line = RowPresenter.buildApproximateStartTimeFieldLine({ start_time: ZooClockTimeHelper.displayString(10, 2) });

   assert.equal(
      line,
      RowPresentationHelper.buildTimeFieldLine(
         Strings.format.approximate(`m${roundedMinutes}`)
      )
   );
});


test('Test_BuildApproximateStartTimeFieldLine_TestMissingStart_ExpectEmpty', () => {
   const originalParse = DayPlannerScheduleController.parseClockTimeMinutes;
   const originalFormat = DayPlannerScheduleController.formatMinutesAsClockTime;
   DayPlannerScheduleController.parseClockTimeMinutes = () => Number.NaN;
   DayPlannerScheduleController.formatMinutesAsClockTime = (minutes) => `m${minutes}`;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.parseClockTimeMinutes = originalParse;
      DayPlannerScheduleController.formatMinutesAsClockTime = originalFormat;
   });

   const line = RowPresenter.buildApproximateStartTimeFieldLine({});

   assert.equal(line, '');
});


test('Test_BuildMetaLines_TestValues_ExpectFiltered', () => {
   const first = AFRICAN_LION;
   const second = 'Snow Leopard';
   const lines = [first, '', second, null];

   const metaLines = RowPresenter.buildMetaLines(lines);

   assert.deepEqual(metaLines, [first, second]);
});


test('Test_BuildTitleLinkRowProps_TestLink_ExpectNameHref', () => {
   const link = 'https://zoo.example';

   const props = RowPresenter.buildTitleLinkRowProps(link);

   assert.equal(props.nameHref, link);
   assert.equal(props.onNameClick, undefined);
   assert.equal(props.nameButtonLabelTemplate, Strings.itinerary.panel.nameButtonInfo);
});
