import assert from 'node:assert/strict';
import test from 'node:test';

import { FlatpickrActivationBinder } from '../../../scripts/datePickers/flatpickrActivationBinder.js';
import { MapControlsBinder } from '../../../scripts/map/mapControlsBinder.js';
import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { Strings } from '../../../scripts/strings.js';
import { VisitDateAdapter } from '../../../scripts/visitDates/visitDateAdapter.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

installDomTestHooks();


function _createMapPickerInstance() {
   const selectedDateElem = document.createElement('span');
   selectedDateElem.focus = () => {};
   const calendar = document.createElement('div');
   calendar.appendChild(selectedDateElem);

   return {
      isOpen: false,
      openCalls: 0,
      calendarContainer: calendar,
      selectedDateElem,
      todayDateElem: null,
      config: {
         onOpen: [],
         onClose: [],
      },
      open() {
         this.isOpen = true;
         this.openCalls += 1;
         this.config.onOpen.forEach((hook) => hook());
      },
      close() {
         this.isOpen = false;
         this.config.onClose.forEach((hook) => hook());
      },
   };
}


function _initMapControlsWithPicker(mapPreset, mapDateInput, fp) {
   const originalInitPicker = MapControlsBinder.initMapDatePicker;
   MapControlsBinder.initMapDatePicker = () => fp;

   using cleanup = deferCleanup(() => {
      MapControlsBinder.initMapDatePicker = originalInitPicker;
   });

   MapControlsBinder.initMapControls({
      mapPreset,
      mapDateInput,
      onUpdate: () => {},
   });

   return cleanup;
}


function _captureDocumentKeydownListeners() {
   const listeners = [];
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;

   document.addEventListener = (name, handler) => {
      if (name === 'keydown') {
         listeners.push(handler);
      }
   };
   document.removeEventListener = (name, handler) => {
      const index = listeners.indexOf(handler);

      if (name === 'keydown' && index !== -1) {
         listeners.splice(index, 1);
      }
   };

   const cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      document.removeEventListener = originalRemove;
   });

   return { listeners, cleanup };
}


test('Test_InitMapControls_TestPointerOpen_ExpectDefaultMouseFocusPrevented', () => {
   const fp = _createMapPickerInstance();
   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');
   const prevented = [];

   using cleanup = _initMapControlsWithPicker(mapPreset, mapDateInput, fp);

   mapDateInput.listeners.mousedown({
      button: 0,
      preventDefault() {
         prevented.push(true);
      },
   });

   assert.deepEqual(prevented, [true]);
   assert.equal(fp.isOpen, true);
});


test('Test_InitMapControls_TestEscapeAfterPointerOpen_ExpectPickerCloses', () => {
   const documentKeydown = _captureDocumentKeydownListeners();
   using documentCleanup = documentKeydown.cleanup;
   const fp = _createMapPickerInstance();
   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');

   using cleanup = _initMapControlsWithPicker(mapPreset, mapDateInput, fp);
   const listenersBeforeOpen = documentKeydown.listeners.length;

   mapDateInput.listeners.mousedown({
      button: 0,
      preventDefault() {},
   });
   const listenersWhileOpen = documentKeydown.listeners.length;

   for (const handler of [...documentKeydown.listeners]) {
      handler({ key: 'Escape' });
   }

   assert.equal(listenersBeforeOpen, 0);
   assert.equal(listenersWhileOpen, 1);
   assert.equal(fp.isOpen, false);
   assert.equal(documentKeydown.listeners.length, 0);
   assert.equal(mapDateInput.getAttribute('aria-expanded'), FlatpickrActivationBinder.EXPANDED_FALSE);
});


test('Test_InitMapControls_TestActivationBinder_ExpectComboboxAttributes', () => {
   const fp = _createMapPickerInstance();
   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');

   using cleanup = _initMapControlsWithPicker(mapPreset, mapDateInput, fp);

   assert.equal(mapDateInput.getAttribute('role'), FlatpickrActivationBinder.INPUT_ROLE);
   assert.equal(mapDateInput.getAttribute('aria-haspopup'), FlatpickrActivationBinder.HAS_POPUP_VALUE);
   assert.equal(mapDateInput.getAttribute('aria-expanded'), FlatpickrActivationBinder.EXPANDED_FALSE);
   assert.equal(mapDateInput.getAttribute('aria-controls'), fp.calendarContainer.id);
});


test('Test_InitMapControls_TestDateOpenAndClose_ExpectAriaExpandedToggles', () => {
   const fp = _createMapPickerInstance();
   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');

   using cleanup = _initMapControlsWithPicker(mapPreset, mapDateInput, fp);

   mapDateInput.listeners.keydown({ key: 'Enter', preventDefault() {}, stopPropagation() {} });
   const expandedAfterKeyboardOpen = mapDateInput.getAttribute('aria-expanded');
   const openCallsAfterKeyboardOpen = fp.openCalls;
   fp.close();
   const expandedAfterClose = mapDateInput.getAttribute('aria-expanded');

   mapDateInput.listeners.mousedown({ button: 0, preventDefault() {} });
   const expandedAfterPointerOpen = mapDateInput.getAttribute('aria-expanded');
   fp.close();

   assert.equal(expandedAfterKeyboardOpen, FlatpickrActivationBinder.EXPANDED_TRUE);
   assert.equal(openCallsAfterKeyboardOpen, 1);
   assert.equal(expandedAfterClose, FlatpickrActivationBinder.EXPANDED_FALSE);
   assert.equal(expandedAfterPointerOpen, FlatpickrActivationBinder.EXPANDED_TRUE);
   assert.equal(mapDateInput.getAttribute('aria-expanded'), FlatpickrActivationBinder.EXPANDED_FALSE);
});


test('Test_InitMapControls_TestOtherPreset_ExpectBinderDoesNotOpen', () => {
   const fp = _createMapPickerInstance();
   const mapPreset = document.createElement('select');
   mapPreset.value = 'today';
   const mapDateInput = document.createElement('input');

   using cleanup = _initMapControlsWithPicker(mapPreset, mapDateInput, fp);

   mapDateInput.listeners.mousedown({ button: 0, preventDefault() {} });
   mapDateInput.listeners.keydown({ key: 'Enter', preventDefault() {}, stopPropagation() {} });

   assert.equal(fp.openCalls, 0);
   assert.equal(fp.isOpen, false);
   assert.equal(mapDateInput.disabled, true);
   assert.equal(mapDateInput.getAttribute('aria-expanded'), FlatpickrActivationBinder.EXPANDED_FALSE);
});


test('Test_BlurMapDateInput_TestInputAndActive_ExpectBlurCalls', () => {
   const blurs = [];
   const mapDateInput = { blur: () => blurs.push('input') };
   const originalActive = Object.getOwnPropertyDescriptor(document, 'activeElement');
   Object.defineProperty(document, 'activeElement', {
      configurable: true,
      get: () => ({ blur: () => blurs.push('active') }),
   });

   using cleanup = deferCleanup(() => {
      if (originalActive) {
         Object.defineProperty(document, 'activeElement', originalActive);
      } else {
         delete document.activeElement;
      }
   });

   MapControlsBinder.blurMapDateInput(mapDateInput);
   MapControlsBinder.blurMapDateInput(null);

   assert.deepEqual(blurs, ['input', 'active', 'active']);
});


test('Test_CloseMapDatePicker_TestOpenPicker_ExpectCloseWithoutBlur', () => {
   const closes = [];
   const blurs = [];
   const originalBlur = MapControlsBinder.blurMapDateInput;
   MapControlsBinder.blurMapDateInput = (nextInput) => {
      blurs.push(nextInput);
   };

   using cleanup = deferCleanup(() => {
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   MapControlsBinder.closeMapDatePicker({ isOpen: true, close: () => closes.push(true) });

   assert.deepEqual(closes, [true]);
   assert.deepEqual(blurs, []);
});


test('Test_CloseMapDatePicker_TestClosedOrMissingPicker_ExpectNoClose', () => {
   const closes = [];

   MapControlsBinder.closeMapDatePicker({ isOpen: false, close: () => closes.push(true) });
   MapControlsBinder.closeMapDatePicker(null);

   assert.deepEqual(closes, []);
});


test('Test_FinishMapDatePicker_TestKeyboardState_ExpectFocusWithoutBlur', () => {
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const events = [];
   const mapDateInput = { focus: () => events.push('focus') };
   MapControlsBinder.blurMapDateInput = () => events.push('blur');

   using cleanup = deferCleanup(() => {
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   MapControlsBinder.finishMapDatePicker(mapDateInput, { returnFocus: true });
   MapControlsBinder.finishMapDatePicker(null, { returnFocus: true });

   assert.deepEqual(events, ['focus']);
});


test('Test_FinishMapDatePicker_TestPointerState_ExpectBlur', () => {
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const events = [];
   const mapDateInput = { focus: () => events.push('focus') };
   MapControlsBinder.blurMapDateInput = (input) => events.push(input);

   using cleanup = deferCleanup(() => {
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   MapControlsBinder.finishMapDatePicker(mapDateInput, { returnFocus: false });
   MapControlsBinder.finishMapDatePicker(mapDateInput);

   assert.deepEqual(events, [mapDateInput, mapDateInput]);
});


test('Test_FocusMapDatePickerDay_TestSelectedDay_ExpectFocusSelectedDay', () => {
   const events = [];
   const keyboardState = { returnFocus: false };
   const fp = {
      open: () => events.push('open'),
      selectedDateElem: { focus: () => events.push('selected') },
      todayDateElem: { focus: () => events.push('today') },
   };

   MapControlsBinder.focusMapDatePickerDay(fp, keyboardState);

   assert.deepEqual(events, ['selected']);
   assert.equal(keyboardState.returnFocus, true);
});


test('Test_FocusMapDatePickerDay_TestNoSelectedDay_ExpectFocusToday', () => {
   const events = [];
   const fp = {
      open: () => events.push('open'),
      selectedDateElem: null,
      todayDateElem: { focus: () => events.push('today') },
   };

   MapControlsBinder.focusMapDatePickerDay(fp, {});

   assert.deepEqual(events, ['today']);
});


test('Test_FocusMapDatePickerDay_TestNoPicker_ExpectNoThrow', () => {
   const keyboardState = {};

   assert.doesNotThrow(() => MapControlsBinder.focusMapDatePickerDay(null, keyboardState));
   assert.equal(keyboardState.returnFocus, true);
});


test('Test_IsSpecificDayPreset_TestSpecificDay_ExpectTrue', () => {
   const isSpecific = MapControlsBinder.isSpecificDayPreset({ value: Strings.map.presetIds.specificDay });

   assert.equal(isSpecific, true);
});


test('Test_IsSpecificDayPreset_TestToday_ExpectFalse', () => {
   const isSpecific = MapControlsBinder.isSpecificDayPreset({ value: 'today' });

   assert.equal(isSpecific, false);
});


test('Test_IsSpecificDayPreset_TestNull_ExpectFalse', () => {
   const isSpecific = MapControlsBinder.isSpecificDayPreset(null);

   assert.equal(isSpecific, false);
});


test('Test_GetCurrentDateStr_TestInput_ExpectValue', () => {
   const iso = DATE_2026_06_15;

   const dateStr = MapControlsBinder.getCurrentDateStr({ value: iso }, null);

   assert.equal(dateStr, iso);
});


test('Test_GetCurrentDateStr_TestPickerInput_ExpectValue', () => {
   const iso = VisitDateValidator.isoDateString(2026, 6, 16);

   const dateStr = MapControlsBinder.getCurrentDateStr({ value: '' }, { input: { value: iso } });

   assert.equal(dateStr, iso);
});


test('Test_GetCurrentDateStr_TestMissing_ExpectEmpty', () => {
   const dateStr = MapControlsBinder.getCurrentDateStr(null, null);

   assert.equal(dateStr, '');
});


test('Test_SyncDateInputVisibility_TestSpecificDay_ExpectInline', () => {
   const mapDateInput = { style: { display: '' } };

   MapControlsBinder.syncDateInputVisibility({ value: Strings.map.presetIds.specificDay }, mapDateInput);

   assert.equal(mapDateInput.style.display, 'inline-block');
   assert.equal(mapDateInput.disabled, false);
});


test('Test_SyncDateInputVisibility_TestToday_ExpectNone', () => {
   const mapDateInput = { style: { display: '' } };

   MapControlsBinder.syncDateInputVisibility({ value: 'today' }, mapDateInput);

   assert.equal(mapDateInput.style.display, 'none');
   assert.equal(mapDateInput.disabled, true);
});


test('Test_UpdateMapForCurrentControls_TestEmptyPreset_ExpectNoUpdate', () => {
   const updates = [];

   MapControlsBinder.updateMapForCurrentControls({
      mapPreset: { value: '' },
      mapDateInput: { value: DATE_2026_06_15 },
      onUpdate: (...args) => updates.push(args),
   });

   assert.deepEqual(updates, []);
});


test('Test_UpdateMapForCurrentControls_TestSpecificDayEmpty_ExpectNoUpdate', () => {
   const updates = [];

   MapControlsBinder.updateMapForCurrentControls({
      mapPreset: { value: Strings.map.presetIds.specificDay },
      mapDateInput: { value: '' },
      fp: { input: { value: '' } },
      onUpdate: (...args) => updates.push(args),
   });

   assert.deepEqual(updates, []);
});


test('Test_UpdateMapForCurrentControls_TestSpecificDay_ExpectIso', () => {
   const updates = [];
   const preset = Strings.map.presetIds.specificDay;
   const iso = DATE_2026_06_15;

   MapControlsBinder.updateMapForCurrentControls({
      mapPreset: { value: preset },
      mapDateInput: { value: iso },
      onUpdate: (...args) => updates.push(args),
   });

   assert.deepEqual(updates, [[preset, iso]]);
});


test('Test_UpdateMapForCurrentControls_TestToday_ExpectNullDate', () => {
   const updates = [];
   const preset = 'today';

   MapControlsBinder.updateMapForCurrentControls({
      mapPreset: { value: preset },
      mapDateInput: { value: '' },
      fp: { input: { value: '' } },
      onUpdate: (...args) => updates.push(args),
   });

   assert.deepEqual(updates.at(Position.LAST), [preset, null]);
});


test('Test_BindChangeListeners_TestInputs_ExpectHandlers', () => {
   const calls = [];
   const first = document.createElement('input');
   const second = document.createElement('input');

   MapControlsBinder.bindChangeListeners([first, null, second], () => calls.push(true));
   first.listeners.change();
   second.listeners.change();

   assert.equal(calls.length, 2);
});


test('Test_BindChangeListeners_TestMissing_ExpectNoOp', () => {
   const bind = () => MapControlsBinder.bindChangeListeners(null, () => {});

   assert.doesNotThrow(bind);
});


test('Test_InitMapDatePicker_TestCallbacks_ExpectFlatpickrOptions', () => {
   const originalInit = VisitDateAdapter.initVisitDateFlatpickr;
   const originalToday = VisitDateValidator.getToday;
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const optionsSeen = [];
   const specificDayChanges = [];
   const blurs = [];
   const floor = new Date(`${VisitDateValidator.isoDateString(2026, 6, 1)}T12:${ZooClockTimeHelper.timeKeyString(0, 0)}`);
   const iso = DATE_2026_06_15;

   VisitDateValidator.getToday = () => floor;
   MapControlsBinder.blurMapDateInput = (input) => {
      blurs.push(input);
   };
   VisitDateAdapter.initVisitDateFlatpickr = (input, options) => {
      optionsSeen.push({ input, options });
      return { id: 'fp', close() {}, open() {} };
   };

   using cleanup = deferCleanup(() => {
      VisitDateAdapter.initVisitDateFlatpickr = originalInit;
      VisitDateValidator.getToday = originalToday;
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   const mapDateInput = { id: 'date' };
   const fp = MapControlsBinder.initMapDatePicker(mapDateInput, {
      mapPreset: { value: Strings.map.presetIds.specificDay },
      onSpecificDayChange: (nextIso) => specificDayChanges.push(nextIso),
   });
   const instance = { close() { instance.closed = true; } };
   optionsSeen.at(Position.FIRST).options.onChange(null, iso, instance);
   optionsSeen.at(Position.FIRST).options.onClose();

   assert.equal(fp.id, 'fp');
   assert.equal(optionsSeen.at(Position.FIRST).options.defaultDate, floor);
   assert.equal(optionsSeen.at(Position.FIRST).options.earliestNoon, floor);
   assert.equal(optionsSeen.at(Position.FIRST).options.clickOpens, false);
   assert.equal(instance.closed, true);
   assert.deepEqual(specificDayChanges, [iso]);
   assert.equal(blurs.length, 2);
});


test('Test_InitMapDatePicker_TestTodayFloor_ExpectEarliestNoon', () => {
   const originalInit = VisitDateAdapter.initVisitDateFlatpickr;
   const originalToday = VisitDateValidator.getToday;
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const optionsSeen = [];
   const earliestSelectableNoon = new Date(`${VisitDateValidator.isoDateString(2026, 7, 1)}T12:${ZooClockTimeHelper.timeKeyString(0, 0)}`);
   VisitDateValidator.getToday = () => new Date(`${VisitDateValidator.isoDateString(2026, 6, 1)}T12:${ZooClockTimeHelper.timeKeyString(0, 0)}`);
   MapControlsBinder.blurMapDateInput = () => {};
   VisitDateAdapter.initVisitDateFlatpickr = (input, options) => {
      optionsSeen.push({ input, options });
      return { id: 'fp', close() {}, open() {} };
   };

   using cleanup = deferCleanup(() => {
      VisitDateAdapter.initVisitDateFlatpickr = originalInit;
      VisitDateValidator.getToday = originalToday;
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   MapControlsBinder.initMapDatePicker({ id: 'date' }, {
      mapPreset: { value: 'today' },
      earliestSelectableNoon,
      onSpecificDayChange: () => {},
   });
   optionsSeen.at(Position.FIRST).options.onChange(null, VisitDateValidator.isoDateString(2026, 7, 2), { close() {} });

   assert.equal(
      optionsSeen.at(Position.FIRST).options.defaultDate.toISOString(),
      earliestSelectableNoon.toISOString()
   );
});


test('Test_HandlePresetChange_TestEmpty_ExpectCloseOnly', () => {
   const updates = [];
   const closes = [];
   const originalSync = MapControlsBinder.syncDateInputVisibility;
   const originalClose = MapControlsBinder.closeMapDatePicker;
   const originalUpdate = MapControlsBinder.updateMapForCurrentControls;
   MapControlsBinder.syncDateInputVisibility = () => {};
   MapControlsBinder.closeMapDatePicker = () => {
      closes.push(true);
   };
   MapControlsBinder.updateMapForCurrentControls = (options) => {
      updates.push(options.mapPreset.value);
   };

   using cleanup = deferCleanup(() => {
      MapControlsBinder.syncDateInputVisibility = originalSync;
      MapControlsBinder.closeMapDatePicker = originalClose;
      MapControlsBinder.updateMapForCurrentControls = originalUpdate;
   });

   MapControlsBinder.handlePresetChange({
      mapPreset: { value: '' },
      mapDateInput: {},
      fp: {},
      onUpdate: () => {},
   });

   assert.deepEqual(updates, []);
   assert.equal(closes.length, Position.SECOND);
});


test('Test_HandlePresetChange_TestToday_ExpectUpdate', () => {
   const updates = [];
   const originalSync = MapControlsBinder.syncDateInputVisibility;
   const originalClose = MapControlsBinder.closeMapDatePicker;
   const originalUpdate = MapControlsBinder.updateMapForCurrentControls;
   const preset = 'today';
   MapControlsBinder.syncDateInputVisibility = () => {};
   MapControlsBinder.closeMapDatePicker = () => {};
   MapControlsBinder.updateMapForCurrentControls = (options) => {
      updates.push(options.mapPreset.value);
   };

   using cleanup = deferCleanup(() => {
      MapControlsBinder.syncDateInputVisibility = originalSync;
      MapControlsBinder.closeMapDatePicker = originalClose;
      MapControlsBinder.updateMapForCurrentControls = originalUpdate;
   });

   MapControlsBinder.handlePresetChange({
      mapPreset: { value: preset },
      mapDateInput: {},
      fp: {},
      onUpdate: () => {},
   });

   assert.deepEqual(updates, [preset]);
});


test('Test_InitMapControls_TestMissingElements_ExpectNull', () => {
   const originalWarn = console.warn;
   const warnings = [];
   console.warn = (...args) => {
      warnings.push(args);
   };

   using cleanup = deferCleanup(() => {
      console.warn = originalWarn;
   });

   const api = MapControlsBinder.initMapControls({});

   assert.equal(api, null);
   assert.equal(warnings.length, Position.SECOND);
});


test('Test_InitMapControls_TestWired_ExpectRefetchAndEvents', () => {
   const originalInitPicker = MapControlsBinder.initMapDatePicker;
   const originalHandlePreset = MapControlsBinder.handlePresetChange;
   const originalUpdate = MapControlsBinder.updateMapForCurrentControls;
   const originalSync = MapControlsBinder.syncDateInputVisibility;
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const opens = [];
   const updates = [];
   const syncs = [];
   const blurs = [];
   let pickerOptions = null;
   const fp = {
      open: () => opens.push(true),
      close() {},
   };
   const iso = VisitDateValidator.isoDateString(2026, 6, 20);

   MapControlsBinder.initMapDatePicker = (_input, options) => {
      pickerOptions = options;
      return fp;
   };
   MapControlsBinder.handlePresetChange = (options) => {
      updates.push(['preset', options.mapPreset.value]);
   };
   MapControlsBinder.updateMapForCurrentControls = (options) => {
      updates.push(['update', options.mapPreset.value]);
   };
   MapControlsBinder.syncDateInputVisibility = () => {
      syncs.push(true);
   };
   MapControlsBinder.blurMapDateInput = (input) => {
      blurs.push(input);
   };

   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');
   const includeOffDisplayCheckbox = document.createElement('input');
   includeOffDisplayCheckbox.type = 'checkbox';
   const radio = document.createElement('input');
   radio.type = 'radio';

   using cleanup = deferCleanup(() => {
      MapControlsBinder.initMapDatePicker = originalInitPicker;
      MapControlsBinder.handlePresetChange = originalHandlePreset;
      MapControlsBinder.updateMapForCurrentControls = originalUpdate;
      MapControlsBinder.syncDateInputVisibility = originalSync;
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   const api = MapControlsBinder.initMapControls({
      mapPreset,
      mapDateInput,
      includeOffDisplayCheckbox,
      includeClosedRestaurantsCheckbox: null,
      includeClosedRestroomsCheckbox: null,
      includeClosedGiftShopsCheckbox: null,
      includeClosedAttractionsCheckbox: null,
      transportationRouteRadios: [radio],
      earliestSelectableNoon: new Date(`${VisitDateValidator.isoDateString(2026, 6, 1)}T12:${ZooClockTimeHelper.timeKeyString(0, 0)}`),
      onUpdate: (...args) => updates.push(['onUpdate', ...args]),
   });
   pickerOptions.onSpecificDayChange(iso);
   mapPreset.listeners.change();
   mapDateInput.listeners.mousedown({ preventDefault() {} });
   includeOffDisplayCheckbox.listeners.change();
   radio.listeners.change();
   mapPreset.value = 'today';
   originalSync(mapPreset, mapDateInput);
   mapDateInput.listeners.mousedown({ preventDefault() {} });
   api.refetch();

   assert.equal(api.flatpickr, fp);
   assert.equal(typeof api.refetch, 'function');
   assert.equal(syncs.length, Position.SECOND);
   assert.deepEqual(updates.at(Position.FIRST), ['onUpdate', Strings.map.presetIds.specificDay, iso]);
   assert.ok(updates.some(([kind]) => kind === 'preset'));
   assert.deepEqual(opens, [true]);
   assert.deepEqual(blurs, []);
   assert.equal(mapDateInput.listeners.focus, undefined);
   assert.ok(updates.some(([kind]) => kind === 'update'));
   assert.equal(opens.length, Position.SECOND);
});


test('Test_InitMapControls_TestPresetEnter_ExpectNativePickerOpens', ({ mock }) => {
   mock.method(MapControlsBinder, 'initMapDatePicker', () => null);
   const mapPreset = document.createElement('select');
   mapPreset.showPicker = mock.fn();
   const preventDefault = mock.fn();
   const enter = { key: 'Enter', isTrusted: true, preventDefault };
   const onUpdate = mock.fn();
   MapControlsBinder.initMapControls({
      mapPreset,
      mapDateInput: document.createElement('input'),
      onUpdate,
   });

   mapPreset.listeners.keydown(enter);
   mapPreset.listeners.keydown({ ...enter, key: ' ' });
   mapPreset.listeners.keydown({ ...enter, repeat: true });
   mapPreset.listeners.keydown({ ...enter, isTrusted: false });

   assert.equal(mapPreset.showPicker.mock.callCount(), 1);
   assert.equal(preventDefault.mock.callCount(), 1);
   assert.equal(onUpdate.mock.callCount(), 0);

   delete mapPreset.showPicker;
   mapPreset.listeners.keydown(enter);
   assert.equal(preventDefault.mock.callCount(), 1);
});


test('Test_InitMapControls_TestPresetSelect_ExpectPointerFocusMarkerBound', ({ mock }) => {
   mock.method(MapControlsBinder, 'initMapDatePicker', () => null);
   const bind = mock.method(PointerFocusMarker, 'bind');
   const mapPreset = document.createElement('select');

   MapControlsBinder.initMapControls({
      mapPreset,
      mapDateInput: document.createElement('input'),
      onUpdate: mock.fn(),
   });

   assert.equal(bind.mock.callCount(), 1);
   assert.equal(bind.mock.calls[0].arguments[0], mapPreset);
});


test('Test_InitMapDatePicker_TestKeyboardState_ExpectFocusOnChangeAndClose', () => {
   const originalInit = VisitDateAdapter.initVisitDateFlatpickr;
   const originalBlur = MapControlsBinder.blurMapDateInput;
   const optionsSeen = [];
   const events = [];
   MapControlsBinder.blurMapDateInput = () => events.push('blur');
   VisitDateAdapter.initVisitDateFlatpickr = (input, options) => {
      optionsSeen.push({ input, options });
      return { id: 'fp', close() {}, open() {} };
   };

   using cleanup = deferCleanup(() => {
      VisitDateAdapter.initVisitDateFlatpickr = originalInit;
      MapControlsBinder.blurMapDateInput = originalBlur;
   });

   MapControlsBinder.initMapDatePicker({ focus: () => events.push('focus') }, {
      mapPreset: { value: Strings.map.presetIds.specificDay },
      earliestSelectableNoon: new Date(`${VisitDateValidator.isoDateString(2026, 6, 1)}T12:${ZooClockTimeHelper.timeKeyString(0, 0)}`),
      keyboardState: { returnFocus: true },
      onSpecificDayChange: () => events.push('change'),
   });
   optionsSeen.at(Position.FIRST).options.onChange(null, DATE_2026_06_15, { close() {} });
   optionsSeen.at(Position.FIRST).options.onClose();

   assert.deepEqual(events, ['focus', 'change', 'focus']);
});


test('Test_InitMapControls_TestDateKeydown_ExpectOpenKeysOpenPicker', () => {
   const originalInitPicker = MapControlsBinder.initMapDatePicker;
   const originalSync = MapControlsBinder.syncDateInputVisibility;
   let pickerOptions = null;
   const opens = [];
   const fp = {
      open: () => opens.push(true),
      close() {},
      selectedDateElem: { focus() {} },
   };
   const makeEvent = (key) => {
      const event = { key, prevented: false, stopped: false };
      event.preventDefault = () => { event.prevented = true; };
      event.stopPropagation = () => { event.stopped = true; };
      return event;
   };

   MapControlsBinder.initMapDatePicker = (_input, options) => {
      pickerOptions = options;
      return fp;
   };
   MapControlsBinder.syncDateInputVisibility = () => {};

   const mapPreset = document.createElement('select');
   mapPreset.value = Strings.map.presetIds.specificDay;
   const mapDateInput = document.createElement('input');

   using cleanup = deferCleanup(() => {
      MapControlsBinder.initMapDatePicker = originalInitPicker;
      MapControlsBinder.syncDateInputVisibility = originalSync;
   });

   MapControlsBinder.initMapControls({
      mapPreset,
      mapDateInput,
      onUpdate: () => {},
   });
   const openEvents = ['Enter', ' ', 'ArrowDown'].map(makeEvent);
   openEvents.forEach((event) => mapDateInput.listeners.keydown(event));
   const keyboardOpenState = pickerOptions.keyboardState.returnFocus;

   const otherKey = makeEvent('a');
   mapDateInput.listeners.keydown(otherKey);

   mapDateInput.listeners.mousedown({ preventDefault() {} });
   const pointerOpenState = pickerOptions.keyboardState.returnFocus;

   mapPreset.value = 'today';
   originalSync(mapPreset, mapDateInput);
   const hiddenDateKey = makeEvent('Enter');
   mapDateInput.listeners.keydown(hiddenDateKey);

   assert.ok(openEvents.every((event) => event.prevented && event.stopped));
   assert.equal(keyboardOpenState, true);
   assert.equal(otherKey.prevented, false);
   assert.equal(pointerOpenState, false);
   assert.equal(hiddenDateKey.prevented, false);
   assert.equal(opens.length, 4);
});


test('Test_RestoreShownVisit_TestFailedDate_ExpectPickerRestoredWithoutChange', () => {
   const mapPreset = createDomNode('select');
   const mapDateInput = createDomNode('input');
   const mapDateField = createDomNode('div', 'map-date-field');
   const readout = createDomNode('span', 'map-date-readout-when');
   mapPreset.value = Strings.map.presetIds.summer;
   mapDateInput.value = VisitDateValidator.isoDateString(2027, 1, 4);
   mapDateInput.style = {};
   mapDateField.querySelector = (selector) => (
      selector === '.map-date-readout-when' ? readout : createDomNode('span', 'map-date-readout')
   );
   const calls = [];
   const fp = {
      setDate: (dateStr, triggerChange) => calls.push([dateStr, triggerChange]),
   };
   const shownDate = VisitDateValidator.isoDateString(2026, 12, 31);

   MapControlsBinder.restoreShownVisit({
      mapPreset,
      mapDateInput,
      mapDateField,
      fp,
      transportationRouteRadios: [],
      displayToggles: [],
      filterSelection: { checkboxes: [], restoreChips: () => {} },
      preset: Strings.map.presetIds.specificDay,
      dateStr: shownDate,
      readout: 'Thu, Dec 31',
   });

   assert.equal(mapDateInput.value, shownDate);
   assert.deepEqual(calls, [[VisitDateValidator.parseLocalDate(shownDate), false]]);
});
