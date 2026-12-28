import assert from 'node:assert/strict';
import test from 'node:test';

import { RecurringScheduleSetControllerFactory } from '../../../../scripts/consoleOperations/forms/recurringScheduleSetControllerFactory.js';
import { RecurringScheduleFormController } from '../../../../scripts/consoleOperations/forms/recurringScheduleFormController.js';
import { RecurringScheduleRowsController } from '../../../../scripts/consoleOperations/forms/recurringScheduleRowsController.js';
import { OpeningScheduleOverlapFragment } from '../../../../scripts/consoleOperations/forms/openingScheduleOverlapFragment.js';
import { OpeningScheduleOverlapErrorType } from '../../../../scripts/shared/enums/openingScheduleOverlapErrorType.js';
import { OpeningScheduleOverlapResolution } from '../../../../scripts/shared/enums/openingScheduleOverlapResolution.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_01_01 = VisitDateValidator.isoDateString(2026, 1, 1);
const LOAD_FAILED = 'load failed';
const ROW_ID_PREFIX = 'rowPrefix';
const TIME_LABEL = 'time label';
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);

test('Test_CreateRecurringScheduleSetController_TestWiring_ExpectRowsFormAndOverlap', async () => {
   const originalForm = RecurringScheduleFormController.createRecurringScheduleFormController;
   const originalRows = RecurringScheduleRowsController.createRecurringScheduleRowsController;
   const originalShow = OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog;
   let captured;
   const rowCalls = [];
   const scheduleRowsController = {
      getRows: () => [{ time: TIME_11_00_AM, monday: true }],
      reset: () => {
         rowCalls.push('reset');
      },
      validate: () => 'row-error',
   };
   let setScheduleImpl = async (payload) => ({ success: true, ...payload });

   RecurringScheduleFormController.createRecurringScheduleFormController = (options) => {
      captured = options;
      return { created: true };
   };
   RecurringScheduleRowsController.createRecurringScheduleRowsController = (options) => {
      rowCalls.push(['createRows', options]);
      return scheduleRowsController;
   };

   using cleanup = deferCleanup(() => {
      RecurringScheduleFormController.createRecurringScheduleFormController = originalForm;
      RecurringScheduleRowsController.createRecurringScheduleRowsController = originalRows;
      OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog = originalShow;
   });

   const controller = RecurringScheduleSetControllerFactory.createRecurringScheduleSetController({
      scheduleRowsEl: { rows: true },
      addScheduleRowEl: { add: true },
      rowIdPrefix: ROW_ID_PREFIX,
      timeLabel: TIME_LABEL,
      startDateEl: {},
      endDateEl: {},
      messageEl: {},
      getSelectionValues: () => ({ entity: 'A' }),
      validateSelection: () => null,
      resetSelection: () => {},
      prepareForm: async () => {},
      loadErrorMessage: LOAD_FAILED,
      successMessage: () => 'saved',
      setSchedule: async (payload) => setScheduleImpl(payload),
      replaceOverlaps: async (payload) => ({ replaced: true, ...payload }),
      trimOverlaps: async (payload) => ({ trimmed: true, ...payload }),
   });

   assert.deepEqual(controller, { created: true });
   assert.deepEqual(rowCalls[0], [
      'createRows',
      {
         rowsEl: { rows: true },
         addRowButtonEl: { add: true },
         rowIdPrefix: ROW_ID_PREFIX,
         timeLabel: TIME_LABEL,
      },
   ]);
   assert.equal(captured.loadErrorMessage, LOAD_FAILED);
   assert.equal(captured.validateRecurringSchedule(), 'row-error');
   assert.equal(captured.shouldReportSubmitFailure({ dismissed: true }), false);

   captured.resetScheduleTimes();
   assert.ok(rowCalls.includes('reset'));

   const successPayload = await captured.submitSchedule({
      entity: 'A',
      startDate: '',
      endDate: '',
      message: 'hi',
      time: 'ignored',
   });
   assert.deepEqual(successPayload, {
      success: true,
      entity: 'A',
      startDate: null,
      endDate: null,
      message: 'hi',
      scheduleRows: [{ time: TIME_11_00_AM, monday: true }],
   });
   assert.equal('time' in successPayload, false);

   setScheduleImpl = async () => ({
      success: false,
      errorType: OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE,
   });

   OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog = async () => (
      OpeningScheduleOverlapResolution.REPLACE
   );
   assert.equal(
      (await captured.submitSchedule({
         entity: 'B',
         startDate: DATE_2026_01_01,
         endDate: '',
         message: '',
      })).replaced,
      true
   );

   OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog = async () => (
      OpeningScheduleOverlapResolution.TRIM
   );
   assert.equal(
      (await captured.submitSchedule({
         entity: 'B',
         startDate: DATE_2026_01_01,
         endDate: '',
         message: '',
      })).trimmed,
      true
   );

   OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog = async () => null;
   assert.deepEqual(
      await captured.submitSchedule({
         entity: 'B',
         startDate: DATE_2026_01_01,
         endDate: '',
         message: '',
      }),
      { success: false, dismissed: true }
   );
});
