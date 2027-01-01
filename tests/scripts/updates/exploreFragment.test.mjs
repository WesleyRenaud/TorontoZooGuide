import assert from 'node:assert/strict';
import test from 'node:test';

import { MapClient } from '../../../scripts/api/mapClient.js';
import { Strings } from '../../../scripts/strings.js';
import { ExploreEventView } from '../../../scripts/updates/exploreEventView.js';
import { ExploreFragment } from '../../../scripts/updates/exploreFragment.js';
import { ExploreUpdateView } from '../../../scripts/updates/exploreUpdateView.js';
import { ExploreUpdatesHelper } from '../../../scripts/updates/exploreUpdatesHelper.js';
import { ExploreUpdatesView } from '../../../scripts/updates/exploreUpdatesView.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();

const ORIGINAL_UPDATES = [{ title: 'Morning closure' }, { title: 'Afternoon closure' }];
const ORIGINAL_EVENTS = [{ name: 'Morning show' }, { name: 'Afternoon show' }];
const NEXT_UPDATES = [{ title: 'Evening closure' }];
const NEXT_EVENTS = [{ name: 'Evening show' }];
const OFFLINE_ERROR = 'offline';
const VISIBLE_SUFFIX = ':true';
const NEW_EVENT_VISIBLE = 'Evening show:true';
const NEW_UPDATE_VISIBLE = 'Evening closure:true';
const INACTIVE_MORNING_CLOSURE = 'Morning closure:false';
const INACTIVE_MORNING_SHOW = 'Morning show:false';


function _createExploreList() {
   const sectionEl = document.createElement('div');
   const listEl = document.createElement('div');

   sectionEl.className = 'explore-updates';
   sectionEl.append(listEl);

   return listEl;
}


function _installExploreStubs({
   updates = [{ title: 'Notice' }, { title: 'Alert' }],
   events = [{ name: 'Concert' }],
   resolveActive = (_active, nextUpdates) => (
      nextUpdates.length ? ExploreFragment.EXPLORE_TAB.UPDATES : ExploreFragment.EXPLORE_TAB.EVENTS
   ),
} = {}) {
   const visibility = [];
   const tabs = [];
   const collapsed = [];
   const navs = [];
   const toggleEl = document.createElement('button');
   const updatesTabEl = document.createElement('button');
   const eventsTabEl = document.createElement('button');
   const originals = {
      visibility: ExploreUpdatesView.setExploreSectionVisibility,
      tabs: ExploreUpdatesView.syncExploreTabs,
      collapsed: ExploreUpdatesView.syncExploreCollapsedState,
      nav: ExploreUpdatesView.renderExploreNav,
      clear: ExploreUpdatesView.clearExploreNav,
      toggle: ExploreUpdatesView.getExploreToggleEl,
      tab: ExploreUpdatesView.getExploreTabEl,
      resolve: ExploreUpdatesHelper.resolveActiveTab,
      payload: ExploreUpdatesHelper.buildTodayDatePayload,
      updateCard: ExploreUpdateView.createUpdateCard,
      eventCard: ExploreEventView.createEventCard,
      updates: MapClient.getUpdates,
      events: MapClient.getEvents,
   };

   ExploreUpdatesView.setExploreSectionVisibility = (...args) => {
      visibility.push(args);
   };
   ExploreUpdatesView.syncExploreTabs = (options) => {
      tabs.push(options);
   };
   ExploreUpdatesView.syncExploreCollapsedState = (options) => {
      collapsed.push(options);
   };
   ExploreUpdatesView.renderExploreNav = (options) => {
      navs.push(options);
   };
   ExploreUpdatesView.clearExploreNav = () => {};
   ExploreUpdatesView.getExploreToggleEl = () => toggleEl;
   ExploreUpdatesView.getExploreTabEl = (_list, tab) => (
      tab === ExploreFragment.EXPLORE_TAB.UPDATES ? updatesTabEl : eventsTabEl
   );
   ExploreUpdatesHelper.resolveActiveTab = resolveActive;
   ExploreUpdatesHelper.buildTodayDatePayload = () => ({ month: 'JUN', day: 1, year: 2026 });
   ExploreUpdateView.createUpdateCard = (update, active) => {
      const el = document.createElement('div');
      el.textContent = `${update.title}:${active}`;
      return el;
   };
   ExploreEventView.createEventCard = (event, active) => {
      const el = document.createElement('div');
      el.textContent = `${event.name}:${active}`;
      return el;
   };
   MapClient.getUpdates = async () => [...updates];
   MapClient.getEvents = async () => [...events];

   return {
      visibility,
      tabs,
      collapsed,
      navs,
      toggleEl,
      updatesTabEl,
      eventsTabEl,
      restore() {
         ExploreUpdatesView.setExploreSectionVisibility = originals.visibility;
         ExploreUpdatesView.syncExploreTabs = originals.tabs;
         ExploreUpdatesView.syncExploreCollapsedState = originals.collapsed;
         ExploreUpdatesView.renderExploreNav = originals.nav;
         ExploreUpdatesView.clearExploreNav = originals.clear;
         ExploreUpdatesView.getExploreToggleEl = originals.toggle;
         ExploreUpdatesView.getExploreTabEl = originals.tab;
         ExploreUpdatesHelper.resolveActiveTab = originals.resolve;
         ExploreUpdatesHelper.buildTodayDatePayload = originals.payload;
         ExploreUpdateView.createUpdateCard = originals.updateCard;
         ExploreEventView.createEventCard = originals.eventCard;
         MapClient.getUpdates = originals.updates;
         MapClient.getEvents = originals.events;
      },
   };
}


test('Test_CreateExploreUpdates_TestMissingList_ExpectNull', () => {
   const controller = ExploreFragment.createExploreUpdates({});

   assert.equal(controller, null);
});


test('Test_CreateExploreUpdates_TestMissingOptions_ExpectNull', () => {
   const controller = ExploreFragment.createExploreUpdates();

   assert.equal(controller, null);
});


test('Test_CreateExploreUpdates_TestMissingDate_ExpectHidden', async () => {
   const stubs = _installExploreStubs();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   ExploreUpdatesHelper.buildTodayDatePayload = () => ({ month: null, day: null, year: null });
   await controller.refresh({ preset: 'summer' });

   assert.ok(stubs.visibility.some((entry) => entry.at(Position.SECOND) === false));
});


test('Test_CreateExploreUpdates_TestRefresh_ExpectCards', async () => {
   const stubs = _installExploreStubs();
   const expectedCount = 3;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });

   assert.equal(listEl.children.length, expectedCount);
   assert.equal(stubs.tabs.at(Position.LAST).updatesCount, 2);
   assert.equal(stubs.navs.at(Position.LAST).itemCount, 2);
});


test('Test_CreateExploreUpdates_TestStepAndTabs_ExpectActive', async () => {
   const stubs = _installExploreStubs();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });
   stubs.navs.at(Position.LAST).onStep(1);
   const alertActive = listEl.children.at(Position.SECOND).textContent;
   stubs.eventsTabEl.click();
   stubs.updatesTabEl.click();
   stubs.toggleEl.click();
   const collapsedAfterHide = stubs.collapsed.at(Position.LAST).isCollapsed;
   stubs.toggleEl.click();

   assert.match(alertActive, /Alert:true/);
   assert.equal(collapsedAfterHide, true);
   assert.equal(stubs.collapsed.at(Position.LAST).isCollapsed, false);
});


test('Test_CreateExploreUpdates_TestEventsRefresh_ExpectParade', async () => {
   const stubs = _installExploreStubs({
      updates: [],
      events: [{ name: 'Show' }, { name: 'Parade' }],
      resolveActive: () => ExploreFragment.EXPLORE_TAB.EVENTS,
   });

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });
   stubs.navs.at(Position.LAST).onStep(1);

   assert.equal(stubs.tabs.at(Position.LAST).activeTab, ExploreFragment.EXPLORE_TAB.EVENTS);
   assert.match(listEl.children.at(Position.SECOND).textContent, /Parade:true/);
});


test('Test_CreateExploreUpdates_TestFetchFailure_ExpectPreviousItemsKept', async () => {
   const stubs = _installExploreStubs({ resolveActive: ExploreUpdatesHelper.resolveActiveTab });

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   const dateContext = { preset: Strings.map.presetIds.summer };
   await controller.refresh(dateContext);
   stubs.eventsTabEl.click();

   const previousText = Array.from(listEl.children, item => item.textContent);
   assert.equal(previousText.length, 3);

   const clearedNav = [];
   ExploreUpdatesView.clearExploreNav = () => {
      clearedNav.push(true);
   };
   const fail = async () => {
      throw new Error('fail');
   };
   MapClient.getUpdates = fail;
   MapClient.getEvents = fail;
   await controller.refresh(dateContext);

   assert.deepEqual(Array.from(listEl.children, item => item.textContent), previousText);
   assert.deepEqual(stubs.visibility.at(Position.LAST), [listEl, true]);
   assert.deepEqual(clearedNav, []);
});


test('Test_CreateExploreUpdates_TestFailedRefresh_ExpectCurrentCardAndListsKept', async () => {
   const failures = [
      { updates: true, events: true },
      { updates: true, events: false },
      { updates: false, events: true },
   ];

   for (const tab of [ExploreFragment.EXPLORE_TAB.UPDATES, ExploreFragment.EXPLORE_TAB.EVENTS]) {
      for (const failure of failures) {
         const stubs = _installExploreStubs({
            updates: ORIGINAL_UPDATES,
            events: ORIGINAL_EVENTS,
            resolveActive: ExploreUpdatesHelper.resolveActiveTab,
         });

         using cleanup = deferCleanup(() => {
            stubs.restore();
         });

         const listEl = _createExploreList();
         const controller = ExploreFragment.createExploreUpdates({ listEl });
         const dateContext = { preset: Strings.map.presetIds.summer };
         const cards = () => Array.from(listEl.children, item => item.textContent);
         await controller.refresh(dateContext);
         const eventTab = tab === ExploreFragment.EXPLORE_TAB.EVENTS;

         if (eventTab) {
            stubs.eventsTabEl.click();
         }
         stubs.navs.at(Position.LAST).onStep(1);

         const previous = eventTab
            ? [INACTIVE_MORNING_CLOSURE, 'Afternoon closure:false', INACTIVE_MORNING_SHOW, 'Afternoon show:true']
            : [INACTIVE_MORNING_CLOSURE, 'Afternoon closure:true', INACTIVE_MORNING_SHOW, 'Afternoon show:false'];
         assert.deepEqual(cards(), previous);

         MapClient.getUpdates = async () => {
            if (failure.updates) {
               throw new Error(OFFLINE_ERROR);
            }
            return [...NEXT_UPDATES];
         };
         MapClient.getEvents = async () => {
            if (failure.events) {
               throw new Error(OFFLINE_ERROR);
            }
            return [...NEXT_EVENTS];
         };
         await controller.refresh({ preset: Strings.map.presetIds.winter });

         assert.deepEqual(cards(), previous);
         assert.equal(stubs.navs.at(Position.LAST).activeTab, tab);
         assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

         stubs.navs.at(Position.LAST).onStep(1);
         assert.equal(stubs.navs.at(Position.LAST).activeIndex, 0);
         stubs.navs.at(Position.LAST).onStep(1);
         assert.deepEqual(cards(), previous);

         MapClient.getUpdates = async () => structuredClone(ORIGINAL_UPDATES);
         MapClient.getEvents = async () => structuredClone(ORIGINAL_EVENTS);
         await controller.refresh(dateContext);

         assert.deepEqual(cards(), previous);
         assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

         MapClient.getUpdates = async () => [...NEXT_UPDATES];
         MapClient.getEvents = async () => [...NEXT_EVENTS];
         await controller.refresh(dateContext);

         assert.deepEqual(cards(), eventTab
            ? ['Evening closure:false', NEW_EVENT_VISIBLE]
            : [NEW_UPDATE_VISIBLE, 'Evening show:false']);
      }
   }
});


test('Test_CreateExploreUpdates_TestOnlineRefresh_ExpectPlaceKeptOnlyForUnchangedList', async () => {
   for (const tab of [ExploreFragment.EXPLORE_TAB.UPDATES, ExploreFragment.EXPLORE_TAB.EVENTS]) {
      const stubs = _installExploreStubs({
         updates: structuredClone(ORIGINAL_UPDATES),
         events: structuredClone(ORIGINAL_EVENTS),
         resolveActive: ExploreUpdatesHelper.resolveActiveTab,
      });
      using cleanup = deferCleanup(() => {
         stubs.restore();
      });

      const listEl = _createExploreList();
      const controller = ExploreFragment.createExploreUpdates({ listEl });
      const cards = () => Array.from(listEl.children, item => item.textContent);
      const isEvents = tab === ExploreFragment.EXPLORE_TAB.EVENTS;
      let nextUpdates = structuredClone(ORIGINAL_UPDATES);
      let nextEvents = structuredClone(ORIGINAL_EVENTS);
      MapClient.getUpdates = async () => structuredClone(nextUpdates);
      MapClient.getEvents = async () => structuredClone(nextEvents);

      await controller.refresh({ preset: Strings.map.presetIds.specificDay, month: 'JAN', day: 2, year: 2027 });
      if (isEvents) {
         stubs.eventsTabEl.click();
      }
      stubs.navs.at(Position.LAST).onStep(1);
      const previous = cards();
      assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

      await controller.refresh({ preset: Strings.map.presetIds.specificDay, month: 'JAN', day: 2, year: 2027 });
      assert.deepEqual(cards(), previous);
      assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

      await controller.refresh({ preset: Strings.map.presetIds.summer });
      assert.deepEqual(cards(), previous);
      assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

      if (isEvents) {
         nextUpdates = [...structuredClone(ORIGINAL_UPDATES), ...structuredClone(NEXT_UPDATES)];
      }
      else {
         nextEvents = [...structuredClone(ORIGINAL_EVENTS), ...structuredClone(NEXT_EVENTS)];
      }
      await controller.refresh({ preset: Strings.map.presetIds.summer });
      assert.equal(stubs.navs.at(Position.LAST).activeTab, tab);
      assert.equal(stubs.navs.at(Position.LAST).activeIndex, 1);

      if (isEvents) {
         nextEvents = [structuredClone(NEXT_EVENTS[0]), ...structuredClone(ORIGINAL_EVENTS)];
      }
      else {
         nextUpdates = [structuredClone(NEXT_UPDATES[0]), ...structuredClone(ORIGINAL_UPDATES)];
      }
      await controller.refresh({ preset: Strings.map.presetIds.winter });

      assert.equal(stubs.navs.at(Position.LAST).activeTab, tab);
      assert.equal(stubs.navs.at(Position.LAST).activeIndex, 0);
      assert.equal(stubs.navs.at(Position.LAST).itemCount, 3);
      assert.deepEqual(
         cards().filter(card => card.endsWith(VISIBLE_SUFFIX)),
         [isEvents ? NEW_EVENT_VISIBLE : NEW_UPDATE_VISIBLE],
      );
   }
});


test('Test_CreateExploreUpdates_TestTabGuardsAndSingleStep_ExpectNoop', async () => {
   const stubs = _installExploreStubs({
      updates: [{ title: 'Only' }],
      events: [],
      resolveActive: (tab) => tab,
   });
   ExploreUpdatesView.getExploreToggleEl = () => null;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });
   const before = stubs.tabs.length;
   stubs.eventsTabEl.click();
   stubs.updatesTabEl.click();
   stubs.navs.at(Position.LAST).onStep(1);

   assert.equal(stubs.tabs.length, before);
   assert.equal(stubs.tabs.at(Position.LAST).activeTab, ExploreFragment.EXPLORE_TAB.UPDATES);
   assert.equal(listEl.children.length, Position.SECOND);
});


test('Test_CreateExploreUpdates_TestEmptyUpdatesTab_ExpectNoop', async () => {
   const stubs = _installExploreStubs({
      updates: [],
      events: [{ name: 'Show' }],
      resolveActive: () => ExploreFragment.EXPLORE_TAB.EVENTS,
   });
   ExploreUpdatesView.getExploreToggleEl = () => null;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });
   const before = stubs.tabs.length;
   stubs.updatesTabEl.click();

   assert.equal(stubs.tabs.length, before);
   assert.equal(stubs.tabs.at(Position.LAST).activeTab, ExploreFragment.EXPLORE_TAB.EVENTS);
});


test('Test_CreateExploreUpdates_TestInvalidTab_ExpectNoop', async () => {
   const originalUpdatesTab = ExploreFragment.EXPLORE_TAB.UPDATES;
   let allowInvalidReads = false;
   Object.defineProperty(ExploreFragment.EXPLORE_TAB, 'UPDATES', {
      configurable: true,
      get() {
         return allowInvalidReads ? '__invalid__' : originalUpdatesTab;
      },
   });
   const stubs = _installExploreStubs({
      updates: [{ title: 'Notice' }],
      events: [{ name: 'Show' }],
      resolveActive: () => ExploreFragment.EXPLORE_TAB.EVENTS,
   });
   ExploreUpdatesView.getExploreToggleEl = () => null;
   ExploreUpdatesView.getExploreTabEl = (_list, tab) => (
      tab === originalUpdatesTab ? stubs.updatesTabEl : stubs.eventsTabEl
   );

   using cleanup = deferCleanup(() => {
      Object.defineProperty(ExploreFragment.EXPLORE_TAB, 'UPDATES', {
         configurable: true,
         value: originalUpdatesTab,
      });
      stubs.restore();
   });

   const listEl = _createExploreList();
   const controller = ExploreFragment.createExploreUpdates({ listEl });
   await controller.refresh({ preset: 'summer' });
   allowInvalidReads = true;
   const before = stubs.tabs.length;
   stubs.updatesTabEl.click();

   assert.equal(stubs.tabs.length, before);
   assert.equal(stubs.tabs.at(Position.LAST).activeTab, ExploreFragment.EXPLORE_TAB.EVENTS);
});


test('Test_CreateExploreUpdates_TestTabArrows_ExpectFocusAndSelection', async ({ mock }) => {
   const stubs = _installExploreStubs();
   using cleanup = deferCleanup(stubs.restore);
   const focusUpdates = mock.method(stubs.updatesTabEl, 'focus');
   const focusEvents = mock.method(stubs.eventsTabEl, 'focus');
   const preventDefault = mock.fn();
   const controller = ExploreFragment.createExploreUpdates({ listEl: _createExploreList() });
   await controller.refresh({ preset: 'summer' });

   stubs.updatesTabEl.listeners.keydown({ key: 'ArrowRight', preventDefault });
   assert.equal(focusEvents.mock.callCount(), 1);
   assert.equal(stubs.tabs.at(-1).activeTab, ExploreFragment.EXPLORE_TAB.EVENTS);

   stubs.eventsTabEl.listeners.keydown({ key: 'ArrowLeft', preventDefault });
   assert.equal(focusUpdates.mock.callCount(), 1);
   assert.equal(stubs.tabs.at(-1).activeTab, ExploreFragment.EXPLORE_TAB.UPDATES);

   stubs.eventsTabEl.disabled = true;
   stubs.updatesTabEl.listeners.keydown({ key: 'ArrowRight', preventDefault });
   assert.equal(focusEvents.mock.callCount(), 1);
   assert.equal(preventDefault.mock.callCount(), 2);
});


test('Test_CreateExploreUpdates_TestRefreshPresets_ExpectSelectedDateOrToday', async () => {
   const stubs = _installExploreStubs();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const calls = [];
   MapClient.getUpdates = async (payload) => {
      calls.push(payload);
      return [];
   };
   MapClient.getEvents = async (payload) => {
      calls.push(payload);
      return [];
   };

   const controller = ExploreFragment.createExploreUpdates({ listEl: _createExploreList() });
   await controller.refresh({ preset: 'specific-day', month: 'JAN', day: 15, year: 2027 });
   await controller.refresh({ preset: 'summer', month: 'JUL', day: 20, year: 2027 });
   await controller.refresh({ preset: 'winter', month: 'JAN', day: 30, year: 2027 });

   const selected = { month: 'JAN', day: 15, year: 2027 };
   const today = { month: 'JUN', day: 1, year: 2026 };
   assert.deepEqual(calls, [selected, selected, today, today, today, today]);
});
