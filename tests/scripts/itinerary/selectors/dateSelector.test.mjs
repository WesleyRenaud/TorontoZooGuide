import assert from 'node:assert/strict';
import { test } from 'node:test';

import { DraftStore } from '../../../../scripts/itinerary/draftStore.js';
import { DateSelector } from '../../../../scripts/itinerary/selectors/dateSelector.js';
import { DateSelectorTimeFields } from '../../../../scripts/itinerary/selectors/dateSelectorTimeFields.js';
import { DateSelectorView } from '../../../../scripts/itinerary/selectors/dateSelectorView.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { createLocalStorageMock } from '../../helpers/localStorageMock.mjs';
import { makeNoonDate } from '../../helpers/visitDateMock.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_10_00_AM = ZooClockTimeHelper.displayString(10, 0);
const TIME_4_00_PM = ZooClockTimeHelper.displayString(16, 0);
const floor = makeNoonDate(2026, 5, 15);
const _openTime = ZooClockTimeHelper.displayString(9, 30);
const _closeTime = ZooClockTimeHelper.displayString(18, 0);
const _lastAdmissionTime = ZooClockTimeHelper.displayString(17, 0);
const _zooHours = {
   openTime: _openTime,
   closeTime: _closeTime,
   lastAdmissionTime: _lastAdmissionTime,
};
const _earlyArrivalTime = ZooClockTimeHelper.displayString(8, 44);
const _earlyEncounterItinerary = {
   arrivalTime: _earlyArrivalTime,
   wildEncounters: [{ start_time: ZooClockTimeHelper.timeKeyString(8, 45) }],
};

function _createStubPicker() {
   return {
      init() {},
      close() {},
      syncBounds() {},
   };
}

function _createFloorSelectingPicker({ setDate }) {
   return {
      init() {
         setDate(floor, { updateInput: true, persist: false });
      },
      close() {},
      syncBounds() {},
   };
}

function _createStubBubble(dismissals) {
   return {
      dismiss: () => {
         dismissals.push(true);
      },
   };
}

function _createStubTimeInput({ label }) {
   const field = createDomNode('label', 'itinerary-day-time-control');
   field.appendChild(createDomNode('span', 'itinerary-day-time-control-label', label));
   return field;
}

function _createController(options = {}) {
   const { deps = {}, ...controllerOptions } = options;

   return DateSelector.createItineraryDateSelectorController({
      earliestSelectableDate: floor,
      ...controllerOptions,
      deps: {
         getTodayFn: () => floor,
         createPicker: _createStubPicker,
         getZooHoursFn: async () => _zooHours,
         makeTimeInput: _createStubTimeInput,
         ...deps,
      },
   });
}

installDomTestHooks({
   before: () => {
      globalThis.localStorage = createLocalStorageMock();
   },
   after: () => {
      delete globalThis.localStorage;
   },
});


test('Test_BuildDateSelectorView_TestShell_ExpectVisitDateParts', () => {
   const view = DateSelectorView.buildDateSelectorView();

   assert.equal(view.root.className, 'itin-overlay');
   assert.equal(
      view.root.querySelector('.itin-h1')?.textContent,
      Strings.itinerary.selectors.titleDate
   );
   assert.equal(view.inputEl.className, 'itin-date-input');
   assert.equal(view.nextButtonEl.textContent, Strings.itinerary.actions.next);
});


test('Test_CreateItineraryDateSelectorController_TestShowAndHide_ExpectMountManaged', () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const controller = _createController({
      mountEl,
   });

   controller.show();

   assert.equal(mountEl.children.length, 1);
   assert.ok(mountEl.querySelector('.itin-date-input'));

   controller.hide();

   assert.equal(mountEl.children.length, 0);
});


test('Test_CreateItineraryDateSelectorController_TestNext_ExpectSavedDate', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const savedDates = [];
   const selectedDate = makeNoonDate(2026, 5, 16);
   const controller = _createController({
      mountEl,
      onSave: (isoDate) => {
         savedDates.push(isoDate);
      },
   });
   controller.show();
   controller.setDate(selectedDate);

   mountEl.querySelector('.itin-next')?.click();
   await Promise.resolve();

   assert.deepEqual(savedDates, [VisitDateValidator.toISODate(selectedDate)]);
   assert.equal(mountEl.children.length, 1);
});


test('Test_CreateItineraryDateSelectorController_TestShowAgainAfterNext_ExpectSelectedDateKept', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const selectedDate = makeNoonDate(2026, 5, 18);
   const controller = _createController({
      mountEl,
      deps: { createPicker: _createFloorSelectingPicker },
   });
   controller.show();
   controller.setDate(selectedDate);
   await Promise.resolve();
   mountEl.querySelector('.itin-next')?.click();
   controller.hide();

   controller.show();

   assert.equal(
      VisitDateValidator.toISODate(controller.getDate()),
      VisitDateValidator.toISODate(selectedDate)
   );
});


test('Test_CreateItineraryDateSelectorController_TestStoredDate_ExpectStoredOverPickerFloor', () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const storedDate = VisitDateValidator.isoDateString(2026, 6, 18);
   DraftStore.setStoredItineraryDate(storedDate);
   const controller = _createController({
      mountEl,
      deps: { createPicker: _createFloorSelectingPicker },
   });

   controller.show();

   assert.equal(VisitDateValidator.toISODate(controller.getDate()), storedDate);
});


test('Test_CreateItineraryDateSelectorController_TestClose_ExpectOnClose', () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const closeCalls = [];
   const closed = 'closed';
   const controller = _createController({
      mountEl,
      onClose: () => {
         closeCalls.push(closed);
      },
   });
   controller.show();

   mountEl.querySelector('.itin-close')?.click();

   assert.deepEqual(closeCalls, [closed]);
});


test('Test_CreateItineraryDateSelectorController_TestHideNextAndTitles_ExpectCustomCopy', async () => {
   const finished = [];
   const mountEl = createDomNode('div', 'wizard-mount');
   const titleText = 'Pick a day';
   const subtitleText = 'Visit soon';
   const selectedDate = makeNoonDate(2026, 5, 17);
   const controller = _createController({
      mountEl,
      hideNextButton: true,
      titleText,
      subtitleText,
      onFinish: (isoDate) => { finished.push(isoDate); },
   });
   controller.show();
   controller.show();
   controller.setDate(selectedDate);

   mountEl.querySelector('.itin-finish')?.click();
   await Promise.resolve();

   assert.equal(mountEl.querySelector('.itin-h1')?.textContent, titleText);
   assert.equal(mountEl.querySelector('.itin-subtitle')?.textContent, subtitleText);
   const nextOnly = [...mountEl.querySelectorAll('.itin-next')]
      .find((button) => !button.classList.contains('itin-finish'));
   assert.equal(nextOnly?.hidden, true);
   assert.deepEqual(finished, [VisitDateValidator.toISODate(selectedDate)]);
});


test('Test_CreateItineraryDateSelectorController_TestMissingMount_ExpectNoOp', () => {
   const noMount = _createController();

   assert.doesNotThrow(() => {
      noMount.show();
      noMount.hide();
   });
});


test('Test_CreateItineraryDateSelectorController_TestMissingInput_ExpectNoThrow', () => {
   const noInput = _createController({
      mountEl: createDomNode('div'),
      deps: {
         buildView: () => ({
            root: createDomNode('div'),
            inputEl: null,
            timesMountEl: null,
            nextButtonEl: createDomNode('button', 'itin-next'),
            finishButtonEl: createDomNode('button', 'itin-finish'),
            closeButtonEl: createDomNode('button', 'itin-close'),
         }),
      },
   });

   assert.doesNotThrow(() => {
      noInput.show();
   });
});


test('Test_CreateItineraryDateSelectorController_TestInvalidDate_ExpectNotSaved', () => {
   const blockedMount = createDomNode('div', 'wizard-mount');
   const saved = [];
   const blocked = _createController({
      mountEl: blockedMount,
      onSave: (isoDate) => { saved.push(isoDate); },
   });
   blocked.show();
   const originalNormalize = VisitDateValidator.normalizeDate;
   VisitDateValidator.normalizeDate = () => null;

   using cleanup = deferCleanup(() => {
      VisitDateValidator.normalizeDate = originalNormalize;
   });

   [...blockedMount.querySelectorAll('.itin-next')]
      .find((button) => !button.classList.contains('itin-finish'))
      ?.click();

   assert.deepEqual(saved, []);
});


test('Test_CreateItineraryDateSelectorController_TestTimeFields_ExpectMountedAndReadable', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const arrivalTime = TIME_10_00_AM;
   const departureTime = TIME_4_00_PM;
   const hoursDates = [];
   const controller = _createController({
      mountEl,
      initialArrivalTime: arrivalTime,
      initialDepartureTime: departureTime,
      deps: {
         getZooHoursFn: async (isoDate) => {
            hoursDates.push(isoDate);
            return _zooHours;
         },
      },
   });

   controller.show();
   await Promise.resolve();

   assert.equal(controller.getArrivalTime(), arrivalTime);
   assert.equal(controller.getDepartureTime(), departureTime);
   assert.ok(mountEl.querySelector('.itin-date-time-fields'));
   assert.equal(hoursDates.length, 1);
});


test('Test_CreateItineraryDateSelectorController_TestTimeChange_ExpectGettersUpdated', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const nextArrivalTime = ZooClockTimeHelper.displayString(11, 0);
   const nextDepartureTime = ZooClockTimeHelper.displayString(15, 0);
   const timeChanges = [];
   const controller = _createController({
      mountEl,
      deps: {
         makeTimeInput: (config) => {
            timeChanges.push(config.onChange);
            return _createStubTimeInput(config);
         },
      },
   });

   controller.show();
   await Promise.resolve();
   timeChanges.at(Position.FIRST)(nextArrivalTime);
   timeChanges.at(Position.SECOND)(nextDepartureTime);

   assert.equal(controller.getArrivalTime(), nextArrivalTime);
   assert.equal(controller.getDepartureTime(), nextDepartureTime);
});


test('Test_CreateItineraryDateSelectorController_TestInvalidTimeOrder_ExpectNotSaved', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const savedDates = [];
   const selectedDate = makeNoonDate(2026, 5, 16);
   const controller = _createController({
      mountEl,
      initialArrivalTime: TIME_4_00_PM,
      initialDepartureTime: TIME_10_00_AM,
      onSave: (isoDate) => {
         savedDates.push(isoDate);
      },
   });
   controller.show();
   controller.setDate(selectedDate);
   await Promise.resolve();

   mountEl.querySelector('.itin-next')?.click();
   await Promise.resolve();

   assert.deepEqual(savedDates, []);
});


test('Test_CreateItineraryDateSelectorController_TestShow_ExpectTimeFieldsMountedBeforeReturn', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const controller = _createController({
      mountEl,
   });

   await controller.show();

   const timesMount = mountEl.querySelector('.itin-date-time-fields');
   assert.equal(Boolean(timesMount), true);
   assert.equal(timesMount.children.length, 2);
});


test('Test_CreateItineraryDateSelectorController_TestBlockedNext_ExpectIssueShownOnTimesMount', async () => {
   const originalShow = DateSelectorTimeFields.showVisitTimesValidationIssue;
   const mountEl = createDomNode('div', 'wizard-mount');
   const shown = [];
   const savedDates = [];
   DateSelectorTimeFields.showVisitTimesValidationIssue = (containerEl, issue) => {
      shown.push({ containerEl, issue });
      return _createStubBubble([]);
   };

   using cleanup = deferCleanup(() => {
      DateSelectorTimeFields.showVisitTimesValidationIssue = originalShow;
   });

   const controller = _createController({
      mountEl,
      initialArrivalTime: TIME_4_00_PM,
      initialDepartureTime: TIME_10_00_AM,
      onSave: (isoDate) => {
         savedDates.push(isoDate);
      },
   });
   controller.show();
   await Promise.resolve();

   mountEl.querySelector('.itin-next')?.click();

   assert.deepEqual(savedDates, []);
   assert.equal(shown.length, 1);
   assert.equal(shown.at(Position.FIRST).containerEl, mountEl.querySelector('.itin-date-time-fields'));
   assert.equal(shown.at(Position.FIRST).issue.message, Strings.itinerary.errors.timeOrderInvalid);
});


test('Test_CreateItineraryDateSelectorController_TestBlockedFinish_ExpectNotFinished', async () => {
   const originalShow = DateSelectorTimeFields.showVisitTimesValidationIssue;
   const mountEl = createDomNode('div', 'wizard-mount');
   const finished = [];
   const shown = [];
   DateSelectorTimeFields.showVisitTimesValidationIssue = (containerEl, issue) => {
      shown.push(issue);
      return _createStubBubble([]);
   };

   using cleanup = deferCleanup(() => {
      DateSelectorTimeFields.showVisitTimesValidationIssue = originalShow;
   });

   const controller = _createController({
      mountEl,
      initialArrivalTime: TIME_4_00_PM,
      initialDepartureTime: TIME_10_00_AM,
      onFinish: (isoDate) => {
         finished.push(isoDate);
      },
   });
   controller.show();
   await Promise.resolve();

   mountEl.querySelector('.itin-finish')?.click();

   assert.deepEqual(finished, []);
   assert.equal(shown.length, 1);
});


test('Test_CreateItineraryDateSelectorController_TestBlockedThenFixed_ExpectBubbleDismissedAndSaved', async () => {
   const originalShow = DateSelectorTimeFields.showVisitTimesValidationIssue;
   const mountEl = createDomNode('div', 'wizard-mount');
   const dismissals = [];
   const savedDates = [];
   const timeChanges = [];
   DateSelectorTimeFields.showVisitTimesValidationIssue = () => _createStubBubble(dismissals);

   using cleanup = deferCleanup(() => {
      DateSelectorTimeFields.showVisitTimesValidationIssue = originalShow;
   });

   const controller = _createController({
      mountEl,
      initialArrivalTime: TIME_4_00_PM,
      initialDepartureTime: TIME_10_00_AM,
      onSave: (isoDate) => {
         savedDates.push(isoDate);
      },
      deps: {
         makeTimeInput: (config) => {
            timeChanges.push(config.onChange);
            return _createStubTimeInput(config);
         },
      },
   });
   controller.show();
   await Promise.resolve();
   mountEl.querySelector('.itin-next')?.click();

   timeChanges.at(Position.FIRST)(TIME_10_00_AM);
   timeChanges.at(Position.SECOND)(TIME_4_00_PM);
   mountEl.querySelector('.itin-next')?.click();

   assert.equal(dismissals.length, 1);
   assert.equal(savedDates.length, 1);
});


test('Test_CreateItineraryDateSelectorController_TestBlockedThenHide_ExpectBubbleDismissed', async () => {
   const originalShow = DateSelectorTimeFields.showVisitTimesValidationIssue;
   const mountEl = createDomNode('div', 'wizard-mount');
   const dismissals = [];
   DateSelectorTimeFields.showVisitTimesValidationIssue = () => _createStubBubble(dismissals);

   using cleanup = deferCleanup(() => {
      DateSelectorTimeFields.showVisitTimesValidationIssue = originalShow;
   });

   const controller = _createController({
      mountEl,
      initialArrivalTime: TIME_4_00_PM,
      initialDepartureTime: TIME_10_00_AM,
   });
   controller.show();
   await Promise.resolve();
   mountEl.querySelector('.itin-next')?.click();

   controller.hide();
   controller.hide();

   assert.equal(dismissals.length, 1);
});


test('Test_CreateItineraryDateSelectorController_TestEarlyEncounterItinerary_ExpectEarlyArrivalSaved', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const savedDates = [];
   const controller = _createController({
      mountEl,
      initialArrivalTime: _earlyArrivalTime,
      initialDepartureTime: TIME_4_00_PM,
      itinerary: _earlyEncounterItinerary,
      onSave: (isoDate) => {
         savedDates.push(isoDate);
      },
   });
   controller.show();
   await Promise.resolve();

   mountEl.querySelector('.itin-next')?.click();

   assert.equal(savedDates.length, 1);
});
