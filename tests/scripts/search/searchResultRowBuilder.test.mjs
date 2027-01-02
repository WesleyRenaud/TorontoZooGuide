import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SearchResultRowBuilder } from '../../../scripts/search/searchResultRowBuilder.js';
import { SearchResultPresenter } from '../../../scripts/search/searchResultPresenter.js';
import { AttractionSelectorModel } from '../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { StoredSelectionNormalizer } from '../../../scripts/itinerary/selectors/base/storedSelectionNormalizer.js';
import { Strings } from '../../../scripts/strings.js';
import { ItemButtonName } from '../../../scripts/shared/itemButtonName.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { NewTabLink } from '../../../scripts/shared/newTabLink.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

import { ClosedExhibitFragment } from '../../../scripts/map/closedExhibitFragment.js';
import { DateContext } from '../../../scripts/map/dateContext.js';
import { FocusAnimator } from '../../../scripts/focus/focusAnimator.js';
import { FocusController } from '../../../scripts/focus/focusController.js';
import { FocusRequest } from '../../../scripts/map/focusRequest.js';
import { MarkerController } from '../../../scripts/markers/markerController.js';
import { FocusTargetFinderHelper } from '../../../scripts/focus/focusTargetFinderHelper.js';
import { ItineraryPathFragment } from '../../../scripts/map/itineraryPathFragment.js';
import { ItineraryPathModel } from '../../../scripts/itinerary/itineraryPathModel.js';
import { MapStore } from '../../../scripts/map/mapStore.js';
import { MapUpdater } from '../../../scripts/map/mapUpdater.js';
import { TransportationRouteFragment } from '../../../scripts/map/transportationRouteFragment.js';
import { SourceHelper } from '../../../scripts/map/sourceHelper.js';

installDomTestHooks();


const FAILED_TO_FETCH = 'Failed to fetch';
const _LION = {
   type: ItemType.ANIMAL,
   species: TestPlaces.animals.AFRICAN_LION,
   exhibit: TestPlaces.exhibits.AFRICA_SAVANNA,
   x_coord: 10,
   y_coord: 20,
};
const _RESTROOM = {
   type: ItemType.RESTROOM,
   title: Strings.entityLabels.restroom,
   x_coord: 30,
   y_coord: 40,
};
const _SHOP = {
   type: ItemType.GIFT_SHOP,
   name: TestPlaces.giftShops.ZOOTIQUE,
   x_coord: 10,
   y_coord: 20,
};
const _PAVILION = {
   type: ItemType.PAVILION,
   name: TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION,
   x_coord: 50,
   y_coord: 60,
};

function _setup(t, selectedTypes = [ItemType.ANIMAL, ItemType.RESTROOM]) {
   const state = {
      selectedTypes,
      rows: {
         [ItemType.ANIMAL]: [_LION],
         [ItemType.RESTROOM]: [_RESTROOM],
         [ItemType.GIFT_SHOP]: [],
         [ItemType.PAVILION]: [_PAVILION],
         [ItemType.TRANSPORTATION_ROUTE]: [],
      },
      requests: [],
      focused: [],
      rendered: [],
      offline: false,
      gate: null,
      route: 'none',
   };
   const store = MapStore.createMapStore();

   t.mock.method(DateContext, 'buildMapDateContext', async () => ({ month: 'JUN', day: 1, year: 2026 }));
   t.mock.method(ClosedExhibitFragment, 'fetchClosedExhibits', async () => []);
   t.mock.method(ClosedExhibitFragment, 'setClosedExhibitOverlaysVisible', () => {});
   t.mock.method(ItineraryPathFragment, 'clearItineraryPathOverlay', () => {});
   t.mock.method(ItineraryPathModel, 'resolveItineraryPath', () => null);
   t.mock.method(ItineraryPathFragment, 'renderItineraryPathOverlay', () => {});
   t.mock.method(TransportationRouteFragment, 'hideTransportationRouteLayers', () => {});
   t.mock.method(TransportationRouteFragment, 'showTransportationRouteLayer', () => {});
   t.mock.method(FocusRequest, 'scheduleFocusRequest', (focus, request) => {
      if (request) {
         focus.focus(request);
      }
   });

   const sources = Object.fromEntries(Object.keys(state.rows).map((type) => [
      type,
      {
         fetch: async (ctx) => {
            state.requests.push({ type, ctx });

            if (state.gate) {
               await state.gate;
            }

            if (state.offline) {
               throw new TypeError(FAILED_TO_FETCH);
            }

            if (type === ItemType.GIFT_SHOP && ctx.giftShopsToInclude.includes(_SHOP.name)) {
               return SourceHelper.setSourceRows(store, type, [...state.rows[type], _SHOP]);
            }

            return SourceHelper.setSourceRows(store, type, state.rows[type]);
         },
      },
   ]));

   const markerSurface = document.createElement('div');
   const layer = MarkerController.createMarkerLayer({
      markerSurface,
      tooltip: { attachToMarker() {} },
      hover: {},
   });
   const controller = FocusController.createFocusController({
      panzoom: {},
      getMarkerByCoord: (key) => layer.getMarkerByCoord(key),
      getViewportEl: () => markerSurface,
      tooltip: {},
      getAllMarkers: () => layer.getAllMarkers(),
   });
   let currentRequest = null;

   t.mock.method(FocusAnimator, 'focusMarker', () => {
      state.focused.push(currentRequest);
   });
   t.mock.method(FocusTargetFinderHelper, 'distToViewportCenter', () => 0);

   const updater = MapUpdater.createMapUpdater({
      store,
      sources,
      markers: {
         render: (rows) => {
            state.rendered = rows;
            layer.render(rows);
         },
      },
      focus: {
         focus: (request) => {
            currentRequest = request;
            return controller.focus(request);
         },
      },
      getIncludeOffDisplay: () => false,
      getIncludeClosedRestaurants: () => false,
      getIncludeClosedRestrooms: () => false,
      getIncludeClosedGiftShops: () => false,
      getIncludeClosedAttractions: () => false,
      getTransportationRoute: () => state.route,
      getSelectedTypes: () => state.selectedTypes,
   });

   const buttonFor = (row) => SearchResultRowBuilder.createFocusButton(row, (next) => (
      updater.focusFromSearchRow(next)
   ));
   const click = (button) => button.listeners.click({ stopPropagation() {} });
   const load = () => updater.updateMap(Strings.map.presetIds.summer, null);

   return {
      state,
      updater,
      buttonFor,
      click,
      load,
   };
}

function _defer(state) {
   let release;
   state.gate = new Promise((resolve) => {
      release = resolve;
   });

   return () => {
      state.gate = null;
      release();
   };
}

async function _flush() {
   await new Promise((resolve) => setImmediate(resolve));
}

function _assertBusy(button, row) {
   assert.equal(button.textContent, Strings.common.loading);
   assert.equal(button.disabled, true);
   assert.equal(button.getAttribute('aria-busy'), 'true');
   assert.equal(button.classList.contains('is-busy'), true);
   assert.equal(
      button.getAttribute('aria-label'),
      ItemButtonName.fromLabel(Strings.common.loading, SearchResultRowBuilder.getRowTitle(row))
   );
}

function _assertRestored(button, row) {
   assert.equal(button.textContent, Strings.common.viewOnMap);
   assert.equal(button.disabled, false);
   assert.equal(button.getAttribute('aria-busy'), 'false');
   assert.equal(button.classList.contains('is-busy'), false);
   assert.equal(
      button.getAttribute('aria-label'),
      ItemButtonName.fromLabel(Strings.common.viewOnMap, SearchResultRowBuilder.getRowTitle(row))
   );
}


test('Test_GetRowTitle_TestPresentation_ExpectCombined', () => {
   const original = SearchResultPresenter.getSearchResultPresentation;
   const title = AFRICAN_LION;
   const suffix = ' (Yard)';
   SearchResultPresenter.getSearchResultPresentation = () => ({
      getTitle: () => title,
      getTitleSuffix: () => suffix,
      getSubtitle: () => 'Savanna',
   });

   using cleanup = deferCleanup(() => {
      SearchResultPresenter.getSearchResultPresentation = original;
   });

   const rowTitle = SearchResultRowBuilder.getRowTitle({});

   assert.equal(rowTitle, `${title}${suffix}`);
});


test('Test_GetRowSubtitle_TestPresentation_ExpectSubtitle', () => {
   const original = SearchResultPresenter.getSearchResultPresentation;
   const subtitle = 'Savanna';
   SearchResultPresenter.getSearchResultPresentation = () => ({
      getTitle: () => AFRICAN_LION,
      getTitleSuffix: () => '',
      getSubtitle: () => subtitle,
   });

   using cleanup = deferCleanup(() => {
      SearchResultPresenter.getSearchResultPresentation = original;
   });

   const rowSubtitle = SearchResultRowBuilder.getRowSubtitle({});

   assert.equal(rowSubtitle, subtitle);
});


test('Test_CreateResultText_TestWithSubtitle_ExpectLeftColumn', () => {
   const originalTitle = SearchResultRowBuilder.getRowTitle;
   const originalSubtitle = SearchResultRowBuilder.getRowSubtitle;
   const title = 'Title';
   const subtitle = 'Subtitle';
   SearchResultRowBuilder.getRowTitle = () => title;
   SearchResultRowBuilder.getRowSubtitle = () => subtitle;

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowTitle = originalTitle;
      SearchResultRowBuilder.getRowSubtitle = originalSubtitle;
   });

   const left = SearchResultRowBuilder.createResultText({});

   assert.equal(left.className, 'animal-result-left');
   assert.equal(left.children.at(Position.FIRST).textContent, title);
   assert.equal(left.children.at(Position.SECOND).textContent, subtitle);
});


test('Test_CreateResultContent_TestRenderer_ExpectRendered', () => {
   const originalGet = SearchResultRowBuilder.getRowLeftRenderers;
   const originalText = SearchResultRowBuilder.createResultText;
   const species = AFRICAN_LION;
   SearchResultRowBuilder.getRowLeftRenderers = () => ({
      [ItemType.ANIMAL]: (row) => {
         const el = document.createElement('div');
         el.className = 'rendered';
         el.textContent = row.species;
         return el;
      },
   });
   SearchResultRowBuilder.createResultText = () => {
      const el = document.createElement('div');
      el.className = 'fallback';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowLeftRenderers = originalGet;
      SearchResultRowBuilder.createResultText = originalText;
   });

   const content = SearchResultRowBuilder.createResultContent({
      type: ItemType.ANIMAL,
      species,
   });

   assert.equal(content.className, 'rendered');
});


test('Test_CreateResultContent_TestUnknown_ExpectFallback', () => {
   const originalGet = SearchResultRowBuilder.getRowLeftRenderers;
   const originalText = SearchResultRowBuilder.createResultText;
   SearchResultRowBuilder.getRowLeftRenderers = () => ({});
   SearchResultRowBuilder.createResultText = () => {
      const el = document.createElement('div');
      el.className = 'fallback';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowLeftRenderers = originalGet;
      SearchResultRowBuilder.createResultText = originalText;
   });

   const content = SearchResultRowBuilder.createResultContent({ type: 'unknown' });

   assert.equal(content.className, 'fallback');
});


test('Test_RowLeftRenderers_TestLinkedTypes_ExpectTitleHrefGetters', () => {
   const renderers = SearchResultRowBuilder.getRowLeftRenderers();
   const attraction = {
      type: ItemType.ATTRACTION,
      info_link: 'https://attraction.example',
   };
   const wildEncounter = {
      type: ItemType.WILD_ENCOUNTER,
      link: 'https://wild.example',
   };

   const attractionTitle = renderers[ItemType.ATTRACTION](attraction)
      .querySelector('.species-link');
   const wildEncounterTitle = renderers[ItemType.WILD_ENCOUNTER](wildEncounter)
      .querySelector('.species-link');

   assert.equal(attractionTitle.getAttribute('href'), attraction.info_link);
   assert.equal(attractionTitle.target, NewTabLink.TARGET);
   assert.equal(wildEncounterTitle.getAttribute('href'), wildEncounter.link);
   assert.equal(wildEncounterTitle.target, NewTabLink.TARGET);
});


test('Test_CreateSearchResultItem_TestFocusClick_ExpectCallback', () => {
   const originalContent = SearchResultRowBuilder.createResultContent;
   const row = { id: 1 };
   const focused = [];
   SearchResultRowBuilder.createResultContent = () => {
      const el = document.createElement('div');
      el.className = 'content';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.createResultContent = originalContent;
   });

   const item = SearchResultRowBuilder.createSearchResultItem(row, (nextRow) => {
      focused.push(nextRow);
   });
   item.children.at(Position.SECOND).listeners.click({ stopPropagation() {} });

   assert.equal(item.className, 'animal-result');
   assert.equal(item.children.at(Position.SECOND).textContent, Strings.common.viewOnMap);
   assert.deepEqual(focused, [row]);
});


test('Test_CreateFocusButton_TestRowTitle_ExpectAriaWithTitle', () => {
   const originalTitle = SearchResultRowBuilder.getRowTitle;
   const title = AFRICAN_LION;
   SearchResultRowBuilder.getRowTitle = () => title;

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowTitle = originalTitle;
   });

   const button = SearchResultRowBuilder.createFocusButton({ id: 1 }, () => {});

   assert.equal(button.getAttribute('aria-label'), ItemButtonName.fromLabel(Strings.common.viewOnMap, title));
});


test('Test_CreateSearchResultsFragment_TestRows_ExpectChildren', () => {
   const originalItem = SearchResultRowBuilder.createSearchResultItem;
   const firstId = 'a';
   const rows = [{ id: firstId }, { id: 'b' }];
   SearchResultRowBuilder.createSearchResultItem = (row) => {
      const el = document.createElement('div');
      el.textContent = row.id;
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.createSearchResultItem = originalItem;
   });

   const fragment = SearchResultRowBuilder.createSearchResultsFragment(rows, () => {});

   assert.equal(fragment.children.length, rows.length);
   assert.equal(fragment.children.at(Position.FIRST).textContent, firstId);
});


test('Test_ViewOnMap_TestShownAnimalAndFacilities_ExpectImmediateFocusWithoutRequests', async (t) => {
   const setup = _setup(t, [ItemType.ANIMAL, ItemType.RESTROOM, ItemType.PAVILION]);
   await setup.load();
   setup.state.requests.length = 0;
   setup.state.offline = true;

   for (const row of [_LION, _RESTROOM, _PAVILION]) {
      const button = setup.buttonFor(row);
      const clicked = setup.click(button);

      assert.deepEqual(setup.state.focused.at(Position.LAST), { row, type: row.type });
      assert.equal(button.textContent, Strings.common.viewOnMap);
      assert.equal(button.classList.contains('is-busy'), false);
      await clicked;
   }

   assert.equal(setup.state.focused.length, 3);
   assert.deepEqual(setup.state.requests, []);
});


test('Test_ViewOnMap_TestFilteredOutType_ExpectLoadAndBusyUntilFocused', async (t) => {
   const setup = _setup(t, [ItemType.PAVILION]);
   await setup.load();
   setup.state.selectedTypes = [ItemType.ANIMAL];
   await setup.load();
   setup.state.requests.length = 0;
   const release = _defer(setup.state);
   const button = setup.buttonFor(_PAVILION);

   const clicked = setup.click(button);
   await _flush();

   _assertBusy(button, _PAVILION);
   assert.deepEqual(setup.state.focused, []);
   assert.equal(setup.state.requests.at(Position.FIRST).type, ItemType.PAVILION);

   release();
   await clicked;

   assert.deepEqual(setup.state.focused, [{ row: _PAVILION, type: ItemType.PAVILION }]);
   assert.ok(setup.state.rendered.includes(_PAVILION));
   _assertRestored(button, _PAVILION);
});


test('Test_ViewOnMap_TestHiddenShopSharingLocation_ExpectLoadAndIncludeShop', async (t) => {
   const setup = _setup(t, [ItemType.ANIMAL, ItemType.GIFT_SHOP]);
   await setup.load();
   setup.state.requests.length = 0;
   const release = _defer(setup.state);
   const button = setup.buttonFor(_SHOP);

   const clicked = setup.click(button);
   await _flush();

   _assertBusy(button, _SHOP);
   assert.deepEqual(setup.state.focused, []);
   const shopRequest = setup.state.requests.find((request) => request.type === ItemType.GIFT_SHOP);
   assert.deepEqual(shopRequest.ctx.giftShopsToInclude, [_SHOP.name]);

   release();
   await clicked;
   _assertRestored(button, _SHOP);
   assert.deepEqual(setup.state.focused, [{ row: _SHOP, type: ItemType.GIFT_SHOP }]);

   setup.state.requests.length = 0;
   await setup.click(button);
   assert.deepEqual(setup.state.requests, []);
   assert.equal(setup.state.focused.length, 2);
});


test('Test_ViewOnMap_TestOfflineLoadFailure_ExpectRestoredButtonAndPreviousMap', async (t) => {
   const setup = _setup(t);
   await setup.load();
   setup.state.offline = true;
   const release = _defer(setup.state);
   const button = setup.buttonFor(_SHOP);

   const clicked = setup.click(button);
   await _flush();
   _assertBusy(button, _SHOP);

   release();
   await clicked;

   _assertRestored(button, _SHOP);
   assert.deepEqual(setup.state.focused, []);
   assert.deepEqual(setup.state.rendered, [_LION, _RESTROOM]);
});


test('Test_ViewOnMap_TestOtherAnimalAtSameLocationOrMoved_ExpectReload', async (t) => {
   const setup = _setup(t);
   await setup.load();
   const otherAnimal = { ..._LION, species: TestPlaces.animals.AMUR_TIGER };
   const movedRestroom = { ..._RESTROOM, x_coord: _RESTROOM.y_coord };

   assert.equal(await setup.updater.focusFromSearchRow(otherAnimal), true);
   assert.equal(await setup.updater.focusFromSearchRow(movedRestroom), true);

   assert.deepEqual(setup.state.focused, []);
   assert.equal(
      setup.state.requests.filter((request) => request.type === ItemType.ANIMAL).length,
      3
   );
});


test('Test_ViewOnMap_TestFilteredOutTypeSharingLocation_ExpectLoadAndBusy', async (t) => {
   const setup = _setup(t, [ItemType.ANIMAL]);
   const restroom = { ..._RESTROOM, x_coord: _LION.x_coord, y_coord: _LION.y_coord };
   setup.state.rows[ItemType.RESTROOM] = [restroom];
   await setup.load();
   setup.state.requests.length = 0;
   const release = _defer(setup.state);
   const button = setup.buttonFor(restroom);

   const clicked = setup.click(button);
   await _flush();

   _assertBusy(button, restroom);
   assert.deepEqual(setup.state.focused, []);

   release();
   await clicked;

   assert.deepEqual(setup.state.focused, [{ row: restroom, type: ItemType.RESTROOM }]);
   assert.ok(setup.state.rendered.includes(restroom));
   _assertRestored(button, restroom);
});


test('Test_ViewOnMap_TestFailedFilterUpdate_ExpectPreviousShownItemStillOpens', async (t) => {
   const setup = _setup(t);
   await setup.load();
   setup.state.selectedTypes = [ItemType.PAVILION];
   await setup.load();

   assert.deepEqual(setup.state.rendered, [_PAVILION]);

   setup.state.selectedTypes = [ItemType.ANIMAL];
   setup.state.offline = true;
   await setup.load();
   setup.state.requests.length = 0;

   assert.equal(setup.updater.focusFromSearchRow(_PAVILION), null);
   assert.deepEqual(setup.state.focused, [{ row: _PAVILION, type: ItemType.PAVILION }]);
   assert.deepEqual(setup.state.requests, []);
});


test('Test_ViewOnMap_TestClearedMap_ExpectPreviousItemReloaded', async (t) => {
   const setup = _setup(t);
   await setup.load();
   setup.state.selectedTypes = [];
   await setup.load();
   setup.state.requests.length = 0;

   assert.equal(await setup.updater.focusFromSearchRow(_LION), true);

   assert.deepEqual(setup.state.requests.map((request) => request.type), [ItemType.ANIMAL]);
   assert.deepEqual(setup.state.focused, [{ row: _LION, type: ItemType.ANIMAL }]);
});


test('Test_ViewOnMap_TestItineraryItems_ExpectImmediateFocus', async (t) => {
   const setup = _setup(t);
   await setup.updater.updateMap(Strings.map.presetIds.summer, null, {
      itinerary: { animals: [_LION] },
   });

   assert.equal(setup.updater.focusFromSearchRow(_LION), null);

   assert.deepEqual(setup.state.focused, [{ row: _LION, type: ItemType.ANIMAL }]);
   assert.deepEqual(setup.state.requests, []);
});


test('Test_ViewOnMap_TestSearchWithoutCoordinates_ExpectMatchByName', async (t) => {
   const setup = _setup(t);
   setup.state.rows[ItemType.ANIMAL] = [
      { ..._LION, x_coord: null },
      { ..._LION, y_coord: null },
      _LION,
   ];
   await setup.load();
   setup.state.requests.length = 0;
   const withoutCoordinates = {
      type: ItemType.ANIMAL,
      species: _LION.species,
      exhibit: _LION.exhibit,
   };

   assert.equal(setup.updater.focusFromSearchRow(_LION), null);
   assert.equal(setup.updater.focusFromSearchRow(withoutCoordinates), null);
   assert.deepEqual(setup.state.requests, []);
});


test('Test_ViewOnMap_TestFacilitiesWithoutNames_ExpectMatchByTypeAndLocation', async (t) => {
   const setup = _setup(t, [ItemType.RESTROOM]);
   const fountain = { type: ItemType.RESTROOM, x_coord: _LION.x_coord, y_coord: _LION.y_coord };
   setup.state.rows[ItemType.RESTROOM] = [_RESTROOM, fountain];
   await setup.load();
   setup.state.requests.length = 0;

   assert.equal(setup.updater.focusFromSearchRow(fountain), null);
   assert.deepEqual(setup.state.requests, []);
});


test('Test_CreateFocusButton_TestPendingActionRejects_ExpectRestoredButton', async () => {
   let reject;
   const pending = new Promise((_resolve, rejectPromise) => {
      reject = rejectPromise;
   });
   const button = SearchResultRowBuilder.createFocusButton(_LION, () => pending);
   const clicked = button.listeners.click({ stopPropagation() {} });
   const error = new Error(FAILED_TO_FETCH);

   _assertBusy(button, _LION);
   reject(error);

   await assert.rejects(clicked, error);
   _assertRestored(button, _LION);
});
