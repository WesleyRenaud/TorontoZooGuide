import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { AttractionHoursController } from '../../../../../scripts/consoleOperations/attractions/controllers/attractionHoursController.js';
import { OpeningScheduleChecker } from '../../../../../scripts/consoleOperations/forms/openingScheduleChecker.js';
import { OpeningScheduleOverlapFragment } from '../../../../../scripts/consoleOperations/forms/openingScheduleOverlapFragment.js';
import { OpeningScheduleOverlapResolution } from '../../../../../scripts/shared/enums/openingScheduleOverlapResolution.js';
import { ConsoleDateFactory } from '../../../../../scripts/datePickers/consoleDateFactory.js';
import { Strings } from '../../../../../scripts/strings.js';
import apiErrorTypeValues from '../../../../../shared/enums/apiErrorType.json' with { type: 'json' };
import { createDomNode } from '../../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const DATE_2026_07_29 = VisitDateValidator.isoDateString(2026, 7, 29);
const DATE_2026_09_07 = VisitDateValidator.isoDateString(2026, 9, 7);
const DATE_2026_10_25 = VisitDateValidator.isoDateString(2026, 10, 25);
const FACE_PAINTING_CARICATURES_AND_HENNA_FRONT_GATES = 'Face Painting, Body Art, and Henna! - Front Gates';
const TIME_10_00_AM = ZooClockTimeHelper.displayString(10, 0);
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);
const TIME_4_00_PM = ZooClockTimeHelper.displayString(16, 0);
const TIME_4_30_PM = ZooClockTimeHelper.displayString(16, 30);
const TIME_5_00_PM = ZooClockTimeHelper.displayString(17, 0);
const TIME_6_00_PM = ZooClockTimeHelper.displayString(18, 0);
const TIME_8_00_AM = ZooClockTimeHelper.displayString(8, 0);
const TIME_8_00_PM = ZooClockTimeHelper.displayString(20, 0);
const TIME_9_30_AM = ZooClockTimeHelper.displayString(9, 30);

installDomTestHooks();

const WEEKDAY_BOUNDS = {
   openTime: TIME_9_30_AM,
   closeTime: TIME_6_00_PM,
};

const WEEKEND_BOUNDS = {
   openTime: TIME_9_30_AM,
   closeTime: ZooClockTimeHelper.displayString(19, 0),
};

function _createFlatpickrSpy() {
   const calls = [];

   return {
      calls,
      initFlatpickrFn: (inputEl, options) => {
         calls.push({ inputEl, options });

         return {
            close() {},
            set(property, value) {
               this[property] = value;
            },
            setDate() {
               inputEl.value = '';
            },
         };
      },
   };
}

function _createField(value = '') {
   return {
      value,
      addEventListener() {},
   };
}

function _createStatusEl() {
   return {
      textContent: '',
      classList: {
         remove() {},
         add() {},
      },
   };
}

function _createController(overrides = {}) {
   return AttractionHoursController.createAttractionHoursScheduleController({
      attractionEl: _createField(CONSERVATION_CAROUSEL),
      startDateEl: _createField(),
      endDateEl: _createField(),
      weekdayStartTimeEl: _createField(TIME_10_00_AM),
      weekdayEndTimeEl: _createField(TIME_4_00_PM),
      weekendHolidayStartTimeEl: _createField(TIME_10_00_AM),
      weekendHolidayEndTimeEl: _createField(TIME_5_00_PM),
      statusEl: _createStatusEl(),
      loadAttractions: async () => [ CONSERVATION_CAROUSEL ],
      loadTimeBounds: async () => ( {
         success: true,
         weekday: WEEKDAY_BOUNDS,
         weekendHoliday: WEEKEND_BOUNDS,
      } ),
      ...overrides,
   });
}


test('Test_CreateAttractionHoursScheduleController_TestMissingTimes_ExpectValidationError', () => {
   const controller = _createController({
      weekdayStartTimeEl: { value: '' },
   });

   assert.equal(
      controller.validateForm(controller.getFormValues()),
      Strings.validation.attractionHoursTimesRequired
   );
});


test('Test_CreateAttractionHoursScheduleController_TestMissingAttraction_ExpectValidationError', () => {
   const controller = _createController({
      attractionEl: { value: '' },
   });

   assert.equal(
      controller.validateForm(controller.getFormValues()),
      Strings.validation.entityRequired(
         Strings.entityLabels.attraction
      )
   );
});


test('Test_CreateAttractionHoursScheduleController_TestWeekdayOrder_ExpectValidationError', () => {
   const controller = _createController({
      weekdayStartTimeEl: { value: TIME_4_00_PM },
      weekdayEndTimeEl: { value: TIME_10_00_AM },
   });

   assert.equal(
      controller.validateForm(controller.getFormValues()),
      Strings.validation.attractionHoursWeekdayOrder
   );
});


test('Test_CreateAttractionHoursScheduleController_TestWeekendOrder_ExpectValidationError', () => {
   const controller = _createController({
      weekendHolidayStartTimeEl: { value: TIME_5_00_PM },
      weekendHolidayEndTimeEl: { value: TIME_10_00_AM },
   });

   assert.equal(
      controller.validateForm(controller.getFormValues()),
      Strings.validation.attractionHoursWeekendHolidayOrder
   );
});


test('Test_CreateAttractionHoursScheduleController_TestValidPayload_ExpectAccepted', () => {
   const controller = _createController();

   assert.equal(controller.validateForm(controller.getFormValues()), null);
});


test('Test_CreateAttractionHoursScheduleController_TestOutOfBoundsTimes_ExpectNoClientValidation', () => {
   const controller = _createController({
      weekdayStartTimeEl: _createField(TIME_8_00_AM),
      weekdayEndTimeEl: _createField(TIME_8_00_PM),
      weekendHolidayStartTimeEl: _createField(TIME_8_00_AM),
      weekendHolidayEndTimeEl: _createField(TIME_8_00_PM),
   });

   assert.equal(controller.validateForm(controller.getFormValues()), null);
});


test('Test_CreateAttractionHoursScheduleController_TestEndBeforeStart_ExpectValidationError', () => {
   const controller = _createController({
      startDateEl: _createField(VisitDateValidator.isoDateString(2026, 6, 20)),
      endDateEl: _createField(VisitDateValidator.isoDateString(2026, 6, 15)),
   });

   assert.equal(
      controller.validateForm(controller.getFormValues()),
      Strings.validation.endDateBeforeStartDate
   );
});


test('Test_CreateAttractionHoursScheduleController_TestShow_ExpectPickerBounds', async () => {
   const applied = [];
   const weekdayStartTimePicker = {
      set(property, value) {
         applied.push({ property, value });
      },
   };
   const controller = _createController({
      weekdayStartTimePicker,
      weekdayEndTimePicker: weekdayStartTimePicker,
      weekendHolidayStartTimePicker: weekdayStartTimePicker,
      weekendHolidayEndTimePicker: weekdayStartTimePicker,
      loadTimeBounds: async () => ( {
         success: true,
         weekday: WEEKDAY_BOUNDS,
         weekendHoliday: WEEKEND_BOUNDS,
      } ),
   });

   await controller.show();

   assert.deepEqual(
      applied.filter((entry) => entry.property === 'minTime'),
      [
         { property: 'minTime', value: TIME_9_30_AM },
         { property: 'minTime', value: TIME_9_30_AM },
         { property: 'minTime', value: TIME_9_30_AM },
         { property: 'minTime', value: TIME_9_30_AM },
      ]
   );
});


test('Test_CreateAttractionHoursScheduleController_TestEndDateChange_ExpectBoundsRefresh', async () => {
   const endDateEl = { value: '', listeners: {} };
   endDateEl.addEventListener = (eventName, handler) => {
      endDateEl.listeners[eventName] = handler;
   };

   const boundCloses = [];
   const controller = _createController({
      endDateEl,
      loadTimeBounds: async ({ scheduleEndDate } = {}) => ( {
         success: true,
         weekday: {
            openTime: TIME_9_30_AM,
            closeTime: scheduleEndDate === DATE_2026_10_25
               ? TIME_4_30_PM
               : TIME_6_00_PM,
         },
         weekendHoliday: WEEKEND_BOUNDS,
      } ),
      weekdayEndTimePicker: {
         set(property, value) {
            if (property === 'maxTime') {
               boundCloses.push(value);
            }
         },
      },
   });

   await controller.show();
   endDateEl.value = DATE_2026_10_25;
   await endDateEl.listeners.change?.();

   assert.deepEqual(boundCloses, [ TIME_6_00_PM, TIME_4_30_PM ]);
});


test('Test_CreateAttractionHoursScheduleController_TestSubmit_ExpectBackendPayload', async () => {
   const savedPayloads = [];
   const statusEl = _createStatusEl();
   const controller = _createController({
      attractionEl: _createField(FACE_PAINTING_CARICATURES_AND_HENNA_FRONT_GATES),
      startDateEl: _createField(DATE_2026_07_29),
      endDateEl: _createField(DATE_2026_09_07),
      weekdayStartTimeEl: _createField(TIME_11_00_AM),
      weekdayEndTimeEl: _createField(TIME_4_00_PM),
      weekendHolidayStartTimeEl: _createField(TIME_11_00_AM),
      weekendHolidayEndTimeEl: _createField(TIME_5_00_PM),
      statusEl,
      saveSchedule: async (payload) => {
         savedPayloads.push(payload);
         return {
            success: true,
            attraction: payload.attraction,
         };
      },
   });

   await controller.submit();

   assert.deepEqual(savedPayloads, [
      {
         attraction: FACE_PAINTING_CARICATURES_AND_HENNA_FRONT_GATES,
         scheduleStartDate: DATE_2026_07_29,
         scheduleEndDate: DATE_2026_09_07,
         weekdayStartTime: TIME_11_00_AM,
         weekdayEndTime: TIME_4_00_PM,
         weekendHolidayStartTime: TIME_11_00_AM,
         weekendHolidayEndTime: TIME_5_00_PM,
      },
   ]);
});


test('Test_CreateAttractionHoursScheduleController_TestSubmit_ExpectBackendError', async () => {
   const statusEl = _createStatusEl();
   const controller = _createController({
      statusEl,
      saveSchedule: async () => ( {
         success: false,
         apiErrorType: apiErrorTypeValues.INVALID_ATTRACTION_HOURS,
      } ),
   });

   await controller.submit();

   assert.equal(
      statusEl.textContent,
      'Attraction hours must fall within regular zoo hours for the selected date range.'
   );
});


test('Test_CreateAttractionHoursScheduleController_TestBoundsFailureHideOverlapAndValidation_ExpectBranches', async (context) => {
   const statusEl = _createStatusEl();

   const boundsFail = _createController({
      statusEl,
      loadTimeBounds: async () => ({
         success: false,
         apiErrorType: apiErrorTypeValues.COULD_NOT_RESOLVE_ATTRACTION_HOURS_TIME_BOUNDS,
      }),
   });

   assert.equal(await boundsFail.refreshTimeBounds(), false);
   assert.ok(statusEl.textContent);

   const showFail = _createController({
      statusEl,
      loadAttractions: async () => {
         throw new Error('load fail');
      },
      activatePanel: () => {},
   });
   await showFail.show();

   assert.ok(statusEl.textContent);

   const hideController = _createController({
      statusEl,
      panelEl: createDomNode('div'),
   });
   hideController.hide();

   const validationSubmit = _createController({
      statusEl,
      attractionEl: _createField(''),
   });
   await validationSubmit.submit();

   assert.ok(statusEl.textContent);

   const hasOverlap = context.mock.method(OpeningScheduleChecker, 'resultHasOpeningScheduleOverlap', () => true);
   const showOverlap = context.mock.method(
      OpeningScheduleOverlapFragment,
      'showOpeningScheduleOverlapDialog',
      async () => OpeningScheduleOverlapResolution.REPLACE
   );

   const overlapReplace = _createController({
      statusEl,
      saveSchedule: async () => ({ success: false }),
      replaceScheduleOverlaps: async () => ({
         success: true,
         attraction: CONSERVATION_CAROUSEL,
      }),
   });
   await overlapReplace.submit();

   showOverlap.mock.mockImplementation(
      async () => OpeningScheduleOverlapResolution.TRIM
   );
   const overlapTrimFail = _createController({
      statusEl,
      saveSchedule: async () => ({ success: false }),
      trimScheduleOverlaps: async () => ({
         success: false,
         apiErrorType: apiErrorTypeValues.INVALID_ATTRACTION_HOURS,
      }),
   });
   await overlapTrimFail.submit();
   assert.ok(statusEl.textContent);

   showOverlap.mock.mockImplementation(async () => null);
   const overlapCancel = _createController({
      statusEl,
      saveSchedule: async () => ({ success: false }),
   });
   await overlapCancel.submit();

   hasOverlap.mock.mockImplementation(() => false);
   const submitThrow = _createController({
      statusEl,
      saveSchedule: async () => {
         throw new Error('network');
      },
   });
   await submitThrow.submit();
   assert.equal(statusEl.textContent, Strings.common.requestFailed);
   showOverlap.mock.restore();
   hasOverlap.mock.restore();

   const showButtonEl = { listeners: {}, addEventListener(name, handler) { this.listeners[name] = handler; } };
   const cancelButtonEl = { listeners: {}, addEventListener(name, handler) { this.listeners[name] = handler; } };
   const submitButtonEl = { listeners: {}, addEventListener(name, handler) { this.listeners[name] = handler; } };
   const startDateEl = { value: '', listeners: {}, addEventListener(name, handler) { this.listeners[name] = handler; } };
   _createController({
      showButtonEl,
      cancelButtonEl,
      submitButtonEl,
      startDateEl,
      panelEl: createDomNode('div'),
      saveSchedule: async () => ({ success: true, attraction: CONSERVATION_CAROUSEL }),
   });
   showButtonEl.listeners.click?.();
   cancelButtonEl.listeners.click?.();
   submitButtonEl.listeners.click?.();
   await startDateEl.listeners.change?.();
});


test('Test_ApplyScheduleTimePickerBounds_TestSetAndClear_ExpectLimits', () => {
   const values = {};
   const picker = {
      set(property, value) {
         values[property] = value;
      },
   };

   ConsoleDateFactory.applyScheduleTimePickerBounds(picker, {
      openTime: TIME_9_30_AM,
      closeTime: TIME_6_00_PM,
   });

   assert.equal(values.minTime, TIME_9_30_AM);
   assert.equal(values.maxTime, TIME_6_00_PM);

   ConsoleDateFactory.applyScheduleTimePickerBounds(picker, null);

   assert.equal(values.minTime, null);
   assert.equal(values.maxTime, null);
});


test('Test_InitAttractionHoursSchedulePickers_TestInit_ExpectPickers', () => {
   const startDateEl = createDomNode('input');
   const endDateEl = createDomNode('input');
   const weekdayStartTimeEl = createDomNode('input');
   const weekdayEndTimeEl = createDomNode('input');
   const weekendHolidayStartTimeEl = createDomNode('input');
   const weekendHolidayEndTimeEl = createDomNode('input');
   const { calls, initFlatpickrFn } = _createFlatpickrSpy();

   const pickers = ConsoleDateFactory.initAttractionHoursSchedulePickers({
      startDateEl,
      endDateEl,
      weekdayStartTimeEl,
      weekdayEndTimeEl,
      weekendHolidayStartTimeEl,
      weekendHolidayEndTimeEl,
   }, { initFlatpickrFn });

   assert.equal(calls.length, 6);
   assert.ok(pickers.weekdayStartTimePicker);
   assert.ok(pickers.weekendHolidayEndTimePicker);
   assert.equal(calls[2].options.enableTime, true);
});
