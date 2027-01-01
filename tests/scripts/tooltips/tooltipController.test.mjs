import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { HoverFragment } from '../../../scripts/markers/hoverFragment.js';
import { MarkerHelper } from '../../../scripts/markers/markerHelper.js';
import { BannerSynchronizer } from '../../../scripts/tooltips/bannerSynchronizer.js';
import { CarouselView } from '../../../scripts/tooltips/carouselView.js';
import { GlobalListener } from '../../../scripts/tooltips/globalListener.js';
import { PositionFragment } from '../../../scripts/tooltips/positionFragment.js';
import { RecoverableImage } from '../../../scripts/assets/recoverableImage.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { TooltipCardElementBuilder } from '../../../scripts/tooltips/renderers/tooltipCardElementBuilder.js';
import { TooltipController } from '../../../scripts/tooltips/tooltipController.js';
import { TooltipRenderer } from '../../../scripts/tooltips/tooltipRenderer.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { Strings } from '../../../scripts/strings.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const ACTUAL_POSITION_TOOLTIP = PositionFragment.positionTooltip;
const CLOSED_TODAY = 'Closed today';
const PEAKS_CAFE = 'Peaks Cafe';
const RESTROOM_CLOSED = 'Restroom closed';
const ENTRANCE_RESTROOM = 'Entrance Restroom';

installDomTestHooks();


function _stubTooltipDeps({ renderResult = true, notice = '' } = {}) {
   const bannerSyncs = [];
   const bannerHides = [];
   const carouselCalls = [];
   const listenerCalls = [];
   const positions = [];
   const visualCalls = [];
   const animalIconCalls = [];
   let onIndexChange = null;
   let stepFn = null;
   let closeFn = null;
   let isOpenFn = null;
   let getItemAtIndex = null;
   let listenerOptions = null;
   const noticeState = { text: notice };

   const originals = {
      banners: BannerSynchronizer.createTooltipBannerSync,
      carousel: CarouselView.createTooltipCarouselView,
      listeners: GlobalListener.createTooltipGlobalListeners,
      position: PositionFragment.positionTooltip,
      applyVisual: MarkerHelper.applyMarkerVisual,
      setAnimal: MarkerHelper.setMarkerToAnimalIcon,
      getRenderer: TooltipRenderer.getRendererForItem,
   };

   BannerSynchronizer.createTooltipBannerSync = (options) => {
      return {
         sync: (item) => bannerSyncs.push(item),
         hideAll: () => bannerHides.push(true),
         getNotice: () => noticeState.text,
      };
   };

   CarouselView.createTooltipCarouselView = (options) => {
      onIndexChange = options.onIndexChange;
      return {
         render: (items) => {
            carouselCalls.push(['render', items]);
            return renderResult;
         },
         showFirst: () => {
            carouselCalls.push(['showFirst']);
            onIndexChange(Position.FIRST);
         },
         clear: () => carouselCalls.push(['clear']),
         step: (delta) => carouselCalls.push(['step', delta]),
         jumpTo: (fn) => carouselCalls.push(['jumpTo', fn]),
      };
   };

   GlobalListener.createTooltipGlobalListeners = (options) => {
      listenerOptions = options;
      stepFn = options.step;
      closeFn = options.close;
      isOpenFn = options.isOpen;
      getItemAtIndex = options.getItemAtIndex;
      return {
         install: () => listenerCalls.push('install'),
         uninstall: () => listenerCalls.push('uninstall'),
      };
   };

   PositionFragment.positionTooltip = (tooltipEl, markerEl) => {
      positions.push([tooltipEl, markerEl]);
   };
   MarkerHelper.applyMarkerVisual = (...args) => visualCalls.push(args);
   MarkerHelper.setMarkerToAnimalIcon = (...args) => animalIconCalls.push(args);

   return {
      bannerSyncs,
      bannerHides,
      noticeState,
      carouselCalls,
      listenerCalls,
      positions,
      visualCalls,
      animalIconCalls,
      getOnIndexChange: () => onIndexChange,
      getStepFn: () => stepFn,
      getCloseFn: () => closeFn,
      getIsOpenFn: () => isOpenFn,
      getItemAtIndex: () => getItemAtIndex,
      getListenerOptions: () => listenerOptions,
      restore() {
         BannerSynchronizer.createTooltipBannerSync = originals.banners;
         CarouselView.createTooltipCarouselView = originals.carousel;
         GlobalListener.createTooltipGlobalListeners = originals.listeners;
         PositionFragment.positionTooltip = originals.position;
         MarkerHelper.applyMarkerVisual = originals.applyVisual;
         MarkerHelper.setMarkerToAnimalIcon = originals.setAnimal;
         TooltipRenderer.getRendererForItem = originals.getRenderer;
      },
   };
}


function _createApi(tooltipEl) {
   return TooltipController.createTooltipController({
      tooltipEl,
      onAnimalCardClick: () => {},
      offDisplayBanner: {},
      restaurantClosedBanner: {},
      restroomMessageBanner: {},
      giftShopClosedBanner: {},
      attractionClosedBanner: {},
      drinkingFountainClosedBanner: {},
   });
}


function _findStatusRegions(parentEl) {
   return parentEl.children.filter((child) => child.getAttribute('role') === 'status');
}


function _createHoverRecorder() {
   return {
      shows: [],
      hides: 0,
      show(text, markerEl) { this.shows.push([text, markerEl]); },
      select(text, markerEl) { this.show(text, markerEl); },
      move() {},
      hide() { this.hides += 1; },
   };
}


function _trackFocus(element) {
   element.focusCalls = [];
   element.focus = (options) => {
      element.focusCalls.push(options);
      document.activeElement = element;
   };
   return element;
}


const DISPLAY_NONE = 'none';
const LABEL_BLOCK = 'block';
const EVENT_MOUSE_MOVE = 'mousemove';
const AWAY = { clientX: 200, clientY: 200 };
const IN_GAP = { clientX: 50, clientY: 66 };

function _setupSelectedLabel() {
   const stubs = _stubTooltipDeps({ renderResult: false });
   const listeners = new Map();
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;

   document.addEventListener = (type, handler) => {
      if (!listeners.has(type)) {
         listeners.set(type, new Set());
      }

      listeners.get(type).add(handler);
   };
   document.removeEventListener = (type, handler) => {
      listeners.get(type)?.delete(handler);
   };
   document.documentElement = document.createElement('div');
   window.innerWidth = 500;
   window.innerHeight = 400;

   const label = document.createElement('div');
   label.style.display = DISPLAY_NONE;
   label.getBoundingClientRect = () => ({ left: 20, right: 80, top: 42, bottom: 62, width: 60, height: 20 });
   const hover = HoverFragment.createHoverTooltip(label);
   const api = TooltipController.createTooltipController({
      tooltipEl: document.createElement('div'),
      hover,
   });

   function marker(text) {
      const element = document.createElement('div');
      element.dataset.hover = text;
      element.getBoundingClientRect = () => ({ left: 40, right: 60, top: 70, bottom: 82, width: 20, height: 12 });
      return element;
   }

   const selected = marker(ENTRANCE_RESTROOM);
   const other = marker(AFRICAN_LION);
   const restroom = [{ type: ItemType.RESTROOM }];
   api.attachToMarker(selected, restroom, hover);
   api.attachToMarker(other, [{ type: ItemType.ANIMAL, species: AFRICAN_LION }], hover);
   api.open(selected, restroom, { showNameLabel: true });

   function dispatchDocument(type, event = {}) {
      for (const handler of [...(listeners.get(type) || [])]) {
         handler(event);
      }
   }

   return {
      label,
      selected,
      other,
      api,
      dispatchDocument,
      move(element) {
         element.listeners.mouseenter({});
         dispatchDocument(EVENT_MOUSE_MOVE, AWAY);
         element.listeners.mousemove({});
      },
      visibleLabel() {
         return label.style.display === LABEL_BLOCK ? label.textContent : null;
      },
      restore() {
         document.addEventListener = originalAdd;
         document.removeEventListener = originalRemove;
         stubs.restore();
      },
   };
}


test('Test_CreateTooltipController_TestOpen_ExpectVisible', () => {
   const stubs = _stubTooltipDeps({ renderResult: true });
   const tooltipEl = document.createElement('div');
   tooltipEl.style.display = 'none';
   const lion = { type: ItemType.ANIMAL, species: AFRICAN_LION };
   const cafe = { type: ItemType.RESTAURANT, name: PEAKS_CAFE };
   const items = [lion, cafe];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.open(markerEl, items);

   assert.equal(tooltipEl.style.display, 'flex');
   assert.equal(tooltipEl.style.pointerEvents, 'auto');
   assert.deepEqual(api.getOpenItems(), items);
   assert.ok(stubs.carouselCalls.some(([kind]) => kind === 'showFirst'));
   assert.ok(stubs.listenerCalls.includes('install'));
   assert.deepEqual(stubs.positions.at(Position.LAST), [tooltipEl, markerEl]);
});


test('Test_CreateTooltipController_TestIndexChange_ExpectBannerSync', () => {
   const stubs = _stubTooltipDeps({ renderResult: true });
   const tooltipEl = document.createElement('div');
   const lion = { type: ItemType.ANIMAL, species: AFRICAN_LION };
   const cafe = { type: ItemType.RESTAURANT, name: PEAKS_CAFE };
   const items = [lion, cafe];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.open(markerEl, items);
   stubs.getOnIndexChange()(Position.FIRST);
   stubs.getOnIndexChange()(Position.SECOND);

   assert.deepEqual(stubs.animalIconCalls.at(Position.LAST)?.at(Position.FIRST), markerEl);
   assert.deepEqual(stubs.bannerSyncs.at(Position.LAST), cafe);
});


test('Test_CreateTooltipController_TestToggle_ExpectClosed', () => {
   const stubs = _stubTooltipDeps({ renderResult: true });
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.open(markerEl, items);
   api.toggle(markerEl, items);

   assert.equal(tooltipEl.style.display, 'none');
   assert.ok(stubs.listenerCalls.includes('uninstall'));
   assert.ok(stubs.bannerHides.length >= Position.SECOND);
   assert.deepEqual(api.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestOpenWithoutMarker_ExpectEmpty', () => {
   const stubs = _stubTooltipDeps({ renderResult: true });
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.open(null, items);

   assert.deepEqual(api.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestRenderFails_ExpectStillInstalled', () => {
   const stubs = _stubTooltipDeps({ renderResult: false });
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.open(markerEl, [{ type: ItemType.ANIMAL, species: AFRICAN_LION }]);

   assert.ok(stubs.listenerCalls.includes('install'));
   assert.ok(stubs.bannerSyncs.length >= Position.SECOND);
   assert.equal(stubs.positions.length, Position.FIRST);
   assert.ok(stubs.getIsOpenFn()());
});


test('Test_CreateTooltipController_TestAttachAndHover_ExpectHandlers', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hoverText = AFRICAN_LION;
   const hover = {
      shows: [],
      moves: [],
      hides: 0,
      show(text, event) { this.shows.push([text, event]); },
      move(event) { this.moves.push(event); },
      hide() { this.hides += 1; },
      leave() { this.hide(); },
   };
   const items = [{ type: ItemType.ANIMAL, species: hoverText }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = hoverText;
   api.attachToMarker(markerEl, items, hover);
   markerEl.listeners.mouseenter({ stopPropagation() {} });
   markerEl.listeners.mousemove({});
   markerEl.listeners.mouseleave();
   markerEl.click();

   assert.equal(hover.shows.at(Position.FIRST).at(Position.FIRST), hoverText);
   assert.equal(hover.moves.length, Position.SECOND);
   assert.equal(hover.hides, 2);
   assert.deepEqual(api.getOpenItems(), items);
});


test('Test_CreateTooltipController_TestHoverWhileOpen_ExpectNoHoverLabel', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const openMarkerEl = document.createElement('div');
   const hoveredMarkerEl = document.createElement('div');
   hoveredMarkerEl.dataset.hover = AFRICAN_LION;
   api.attachToMarker(hoveredMarkerEl, items, hover);
   api.open(openMarkerEl, items);
   hoveredMarkerEl.listeners.mouseenter({ stopPropagation() {} });
   const showsWhileOpen = hover.shows.length;
   api.close();
   hoveredMarkerEl.listeners.mouseenter({ stopPropagation() {} });

   assert.equal(showsWhileOpen, Position.FIRST);
   assert.equal(hover.shows.length, Position.SECOND);
   assert.equal(hover.shows.at(Position.FIRST).at(Position.FIRST), AFRICAN_LION);
});


test('Test_CreateTooltipController_TestNonClickable_ExpectNoOpen', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = {
      shows: [],
      moves: [],
      hides: 0,
      show() {},
      move() {},
      hide() { this.hides += 1; },
   };
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, hover);
   markerEl.click();
   const nonClickable = document.createElement('div');
   api.attachToMarker(nonClickable, items, hover, { clickable: false });
   nonClickable.click();

   assert.equal(api.getOpenItems().length, Position.SECOND);
});


test('Test_CreateTooltipController_TestClickableMarker_ExpectButtonSemantics', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hoverText = TestPlaces.exhibits.AUSTRALASIA_PAVILION;
   const items = [{ type: ItemType.PAVILION, name: hoverText }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = hoverText;
   api.attachToMarker(markerEl, items, _createHoverRecorder());

   assert.equal(markerEl.getAttribute('role'), 'button');
   assert.equal(markerEl.getAttribute('tabindex'), '0');
   assert.equal(markerEl.getAttribute('aria-label'), hoverText);
});


test('Test_CreateTooltipController_TestAnimalCluster_ExpectAccessibleNameStartsWithCount', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const firstSpecies = 'Black Tree Monitor';
   const items = [
      { type: ItemType.ANIMAL, species: firstSpecies },
      ...Array.from({ length: 36 }, (_, index) => ({
         type: ItemType.ANIMAL,
         species: `Other ${index}`,
      })),
   ];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = `${firstSpecies} ${Strings.format.moreCount(36)}`;
   api.attachToMarker(markerEl, items, _createHoverRecorder());

   assert.equal(markerEl.getAttribute('aria-label'), '37 species: Black Tree Monitor and 36 more');
});


test('Test_CreateTooltipController_TestMarkerWithoutHoverText_ExpectFallbackLabel', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.TRANSPORTATION_ROUTE_MARKER }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder());

   assert.equal(markerEl.getAttribute('aria-label'), Strings.map.markerAria);
});


test('Test_CreateTooltipController_TestNonClickableMarker_ExpectNotFocusable', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder(), { clickable: false });

   assert.equal(markerEl.getAttribute('role'), null);
   assert.equal(markerEl.getAttribute('tabindex'), null);
});


test('Test_CreateTooltipController_TestMarkerEnterKey_ExpectOpen', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, hover);
   const notPrevented = markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });

   assert.equal(notPrevented, false);
   assert.equal(hover.hides, 1);
   assert.deepEqual(api.getOpenItems(), items);
});


test('Test_CreateTooltipController_TestMarkerSpaceKeyTwice_ExpectClosed', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: ' ' });
   markerEl.dispatchEvent({ type: 'keydown', key: ' ' });

   assert.deepEqual(api.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestMarkerOtherKey_ExpectIgnored', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   const notPrevented = markerEl.dispatchEvent({ type: 'keydown', key: 'Tab' });

   assert.equal(notPrevented, true);
   assert.deepEqual(api.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestJumpAndStep_ExpectCarousel', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const species = AFRICAN_LION;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.jumpTo((item) => item.species === species);
   stubs.getStepFn()(1);
   const stepped = stubs.carouselCalls.some((call) => call.at(Position.FIRST) === 'step');
   stubs.getCloseFn()();

   assert.equal(stepped, true);
});


test('Test_CreateTooltipController_TestMissingTooltip_ExpectGuards', () => {
   const stubs = _stubTooltipDeps();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const withoutTooltip = _createApi(null);
   withoutTooltip.open(document.createElement('div'), [{ type: ItemType.ANIMAL }]);
   withoutTooltip.close();
   withoutTooltip.reposition();

   assert.deepEqual(withoutTooltip.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestReposition_ExpectPositioned', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.open(markerEl, [{ type: ItemType.RESTAURANT, name: PEAKS_CAFE }]);
   stubs.positions.length = 0;
   api.reposition();
   stubs.getOnIndexChange()(Position.FIRST);

   assert.deepEqual(stubs.positions.at(Position.LAST), [tooltipEl, markerEl]);
   assert.equal(stubs.animalIconCalls.length, Position.FIRST);
});


test('Test_CreateTooltipController_TestSyncMarkerGuards_ExpectNoop', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const onIndexChange = stubs.getOnIndexChange();
   onIndexChange(99);
   const markerEl = document.createElement('div');
   api.open(markerEl, [{ type: ItemType.ANIMAL, species: AFRICAN_LION }]);
   const callsAfterOpen = stubs.animalIconCalls.length;
   onIndexChange(99);
   api.close();
   onIndexChange(Position.FIRST);

   assert.equal(stubs.animalIconCalls.length, callsAfterOpen);
});


test('Test_CreateTooltipController_TestClickableMarker_ExpectCollapsedDisclosureState', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   tooltipEl.id = 'tooltip';
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder());

   assert.equal(markerEl.getAttribute('aria-expanded'), 'false');
   assert.equal(markerEl.getAttribute('aria-controls'), 'tooltip');
   assert.equal(tooltipEl.getAttribute('role'), 'dialog');
   assert.equal(tooltipEl.getAttribute('aria-modal'), null);
});


test('Test_CreateTooltipController_TestMarkerEnterKey_ExpectFocusMovedAndNamed', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   markerEl.dataset.hover = AFRICAN_LION;
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.focus();
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });

   assert.equal(document.activeElement, tooltipEl);
   assert.equal(markerEl.getAttribute('aria-expanded'), 'true');
   assert.equal(tooltipEl.getAttribute('aria-label'), Strings.tooltips.detailsAria(AFRICAN_LION));
});


test('Test_CreateTooltipController_TestMarkerClick_ExpectFocusMoved', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.click();

   assert.equal(document.activeElement, tooltipEl);
});


test('Test_CreateTooltipController_TestProgrammaticOpen_ExpectFocusUnchanged', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const searchBox = _trackFocus(document.createElement('input'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   searchBox.focus();
   api.open(markerEl, items);

   assert.equal(document.activeElement, searchBox);
});


test('Test_CreateTooltipController_TestCloseWithFocusInside_ExpectFocusReturnedToMarker', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   stubs.getCloseFn()();

   assert.equal(document.activeElement, markerEl);
   assert.equal(markerEl.getAttribute('aria-expanded'), 'false');
});


test('Test_CreateTooltipController_TestCloseWithFocusOutside_ExpectFocusUnchanged', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const otherEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   otherEl.focus();
   stubs.getCloseFn()();

   assert.equal(document.activeElement, otherEl);
});


test('Test_CreateTooltipController_TestTabFromOpenMarker_ExpectFocusIntoTooltip', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   tooltipEl.style.display = 'none';
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   api.open(markerEl, items);
   markerEl.focus();
   const notPrevented = markerEl.dispatchEvent({ type: 'keydown', key: 'Tab' });

   assert.equal(notPrevented, false);
   assert.equal(document.activeElement, tooltipEl);
});


test('Test_CreateTooltipController_TestTabFromClosedMarker_ExpectNativeTab', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   tooltipEl.style.display = 'none';
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.focus();
   const notPrevented = markerEl.dispatchEvent({ type: 'keydown', key: 'Tab' });

   assert.equal(notPrevented, true);
   assert.equal(document.activeElement, markerEl);
});


test('Test_CreateTooltipController_TestKeyboardSuspendedOption_ExpectPassedToGlobalListeners', () => {
   const stubs = _stubTooltipDeps();
   const isKeyboardSuspended = () => true;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   TooltipController.createTooltipController({
      tooltipEl: document.createElement('div'),
      isKeyboardSuspended,
   });

   assert.equal(stubs.getListenerOptions().isKeyboardSuspended, isKeyboardSuspended);
});


test('Test_CreateTooltipController_TestMouseClickMarker_ExpectFocusWithoutRing', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'click', detail: 1 });

   assert.equal(document.activeElement, tooltipEl);
   assert.deepEqual(tooltipEl.focusCalls, [{ preventScroll: true, focusVisible: false }]);
   assert.equal(tooltipEl.hasAttribute('data-pointer-opened'), true);

   markerEl.dispatchEvent({ type: 'click', detail: 1 });
   assert.equal(tooltipEl.hasAttribute('data-pointer-opened'), false);
});


test('Test_CreateTooltipController_TestMouseCloseMarker_ExpectOpenerFocusedWithoutRing', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'click', detail: 1 });
   markerEl.dispatchEvent({ type: 'click', detail: 1 });

   assert.equal(document.activeElement, markerEl);
   assert.deepEqual(markerEl.focusCalls, [{ preventScroll: true, focusVisible: false }]);
});


test('Test_CreateTooltipController_TestKeyboardCloseMarker_ExpectOpenerFocusedWithRing', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });

   assert.equal(document.activeElement, markerEl);
   assert.deepEqual(markerEl.focusCalls, [{ preventScroll: true }]);
});


test('Test_CreateTooltipController_TestKeyboardOpenMarker_ExpectFocusRingKept', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   markerEl.dispatchEvent({ type: 'click', detail: 0 });

   assert.deepEqual(tooltipEl.focusCalls, [{ preventScroll: true }, { preventScroll: true }]);
   assert.equal(tooltipEl.hasAttribute('data-pointer-opened'), false);
});


test('Test_CreateTooltipController_TestSpeciesLinkActivation_ExpectPinPassedAsFocusFallback', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];
   const clicks = [];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = TooltipController.createTooltipController({
      tooltipEl,
      onAnimalCardClick: (item, context) => clicks.push([item, context]),
   });
   const markerEl = document.createElement('div');
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   stubs.getListenerOptions().onAnimalCardClick(items[0]);

   assert.deepEqual(clicks, [[items[0], { returnFocusFallback: markerEl }]]);
});


test('Test_CreateTooltipController_TestKeyboardSuspended_ExpectFocusLeaveSuspended', async () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const outside = _trackFocus(document.createElement('div'));
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];
   let suspended = true;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = TooltipController.createTooltipController({
      tooltipEl,
      isKeyboardSuspended: () => suspended,
   });
   const markerEl = _trackFocus(document.createElement('div'));
   api.attachToMarker(markerEl, items, _createHoverRecorder());
   markerEl.dispatchEvent({ type: 'keydown', key: 'Enter' });
   outside.focus();
   tooltipEl.dispatchEvent({ type: 'focusout' });
   await new Promise((resolve) => setTimeout(resolve, 5));

   assert.deepEqual(api.getOpenItems(), items);

   suspended = false;
   tooltipEl.dispatchEvent({ type: 'focusout' });
   await new Promise((resolve) => setTimeout(resolve, 5));

   assert.deepEqual(api.getOpenItems(), []);
});


test('Test_CreateTooltipController_TestOpenWithNotice_ExpectNoticeInDialogName', () => {
   const notice = 'This animal is only visible via the Zoomobile.';
   const stubs = _stubTooltipDeps({ notice });
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.open(document.createElement('div'), items);

   assert.equal(
      tooltipEl.getAttribute('aria-label'),
      Strings.tooltips.detailsWithNoticeAria(AFRICAN_LION, notice)
   );
});


test('Test_CreateTooltipController_TestOpenWithNotice_ExpectDialogRegionAttachedAndSilent', () => {
   const stubs = _stubTooltipDeps({ notice: CLOSED_TODAY });
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.open(document.createElement('div'), items);
   const [dialogRegion] = _findStatusRegions(tooltipEl);

   assert.equal(dialogRegion.getAttribute('aria-live'), 'polite');
   assert.equal(dialogRegion.getAttribute('aria-atomic'), 'true');
   assert.equal(dialogRegion.className, 'sr-only');
   assert.equal(dialogRegion.textContent, '');
});


test('Test_CreateTooltipController_TestIndexChangeWithNotice_ExpectAnnouncedInDialogAndNameUpdated', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.open(document.createElement('div'), items);
   const [dialogRegion] = _findStatusRegions(tooltipEl);

   stubs.noticeState.text = CLOSED_TODAY;
   stubs.getOnIndexChange()(Position.SECOND);

   assert.equal(dialogRegion.textContent, CLOSED_TODAY);
   assert.equal(
      tooltipEl.getAttribute('aria-label'),
      Strings.tooltips.detailsWithNoticeAria(AFRICAN_LION, CLOSED_TODAY)
   );

   stubs.noticeState.text = '';
   stubs.getOnIndexChange()(Position.FIRST);

   assert.equal(dialogRegion.textContent, '');
   assert.equal(tooltipEl.getAttribute('aria-label'), Strings.tooltips.detailsAria(AFRICAN_LION));
});


test('Test_CreateTooltipController_TestRenderFailsWithNotice_ExpectAnnouncedInPageRegion', () => {
   const stubs = _stubTooltipDeps({ renderResult: false, notice: RESTROOM_CLOSED });
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const [pageRegion] = _findStatusRegions(document.body);

   assert.equal(pageRegion.textContent, '');

   api.open(document.createElement('div'), [{ type: ItemType.RESTROOM }]);

   assert.equal(pageRegion.textContent, RESTROOM_CLOSED);
   assert.deepEqual(_findStatusRegions(tooltipEl), []);
});


test('Test_CreateTooltipController_TestClose_ExpectRegionsCleared', () => {
   const stubs = _stubTooltipDeps({ renderResult: false, notice: RESTROOM_CLOSED });
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const [pageRegion] = _findStatusRegions(document.body);
   api.open(document.createElement('div'), [{ type: ItemType.RESTROOM }]);

   api.close();

   assert.equal(pageRegion.textContent, '');
});


test('Test_CreateTooltipController_TestTapMarkerWithoutPopup_ExpectNameLabel', () => {
   const stubs = _stubTooltipDeps({ renderResult: false });
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   hover.leave = () => hover.hide();
   const items = [{ type: 'restroom' }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = ENTRANCE_RESTROOM;
   api.attachToMarker(markerEl, items, hover);
   markerEl.listeners.click({ stopPropagation() {}, detail: 1 });
   const showsAfterTap = hover.shows.length;
   markerEl.listeners.mouseleave({ clientX: 0, clientY: 0 });
   const hidesAfterLeave = hover.hides;
   markerEl.listeners.click({ stopPropagation() {}, detail: 1 });

   assert.equal(showsAfterTap, Position.SECOND);
   assert.equal(hover.shows.at(Position.FIRST).at(Position.FIRST), ENTRANCE_RESTROOM);
   assert.equal(hidesAfterLeave, Position.SECOND);
   assert.ok(hover.hides > hidesAfterLeave);
});


test('Test_CreateTooltipController_TestTapMarkerWithPopup_ExpectNoNameLabel', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = AFRICAN_LION;
   api.attachToMarker(markerEl, items, hover);
   markerEl.listeners.click({ stopPropagation() {}, detail: 1 });

   assert.equal(hover.shows.length, Position.FIRST);
   assert.equal(tooltipEl.style.display, 'flex');
});


test('Test_Open_TestShowNameLabelWithoutPopup_ExpectNameLabel', () => {
   const stubs = _stubTooltipDeps({ renderResult: false });
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.RESTROOM }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = TooltipController.createTooltipController({
      tooltipEl,
      hover,
   });
   const markerEl = document.createElement('div');
   markerEl.dataset.hover = ENTRANCE_RESTROOM;
   api.open(markerEl, items, { moveFocus: true, showNameLabel: true });

   assert.equal(hover.shows.length, Position.SECOND);
   assert.equal(hover.shows.at(Position.FIRST).at(Position.FIRST), ENTRANCE_RESTROOM);
   assert.equal(hover.shows.at(Position.FIRST).at(Position.SECOND), markerEl);
   assert.equal(tooltipEl.style.display, 'none');
});


test('Test_Open_TestShowNameLabelWithPopup_ExpectNoNameLabel', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = TooltipController.createTooltipController({
      tooltipEl,
      hover,
   });
   api.open(document.createElement('div'), items, { moveFocus: true, showNameLabel: true });

   assert.equal(hover.shows.length, Position.FIRST);
   assert.equal(tooltipEl.style.display, 'flex');
});


test('Test_Open_TestShowNameLabelWithoutHover_ExpectNoError', () => {
   const stubs = _stubTooltipDeps({ renderResult: false });
   const tooltipEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   const open = () => api.open(document.createElement('div'), [{ type: ItemType.RESTROOM }], { showNameLabel: true });

   assert.doesNotThrow(open);
});


test('Test_Open_TestHoverLabelShown_ExpectHoverLabelHidden', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const hover = _createHoverRecorder();
   const items = [{ type: ItemType.ANIMAL, species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = TooltipController.createTooltipController({
      tooltipEl,
      hover,
   });
   api.open(document.createElement('div'), items);

   assert.equal(hover.hides, Position.SECOND);
});


test('Test_CreateTooltipController_TestClose_ExpectPointerHidden', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = _trackFocus(document.createElement('div'));
   const opener = _trackFocus(document.createElement('div'));

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const api = _createApi(tooltipEl);
   api.open(opener, [{ type: ItemType.ANIMAL, species: AFRICAN_LION }]);
   tooltipEl.dataset.pointer = 'bottom';

   api.close();

   assert.equal(tooltipEl.style.display, 'none');
   assert.equal(tooltipEl.dataset.pointer, undefined);
});


test('Test_CreateTooltipController_TestImageHiddenAndRestored_ExpectPopupAnchoredToMarker', () => {
   const stubs = _stubTooltipDeps();
   PositionFragment.positionTooltip = ACTUAL_POSITION_TOOLTIP;

   const parent = document.createElement('div');
   const tooltipEl = document.createElement('div');
   const markerEl = document.createElement('div');
   const frame = TooltipCardElementBuilder.createTooltipImageFrame({
      src: 'lion.jpg',
      alt: AFRICAN_LION,
   });
   const image = frame.querySelector('img');
   parent.appendChild(tooltipEl);
   tooltipEl.appendChild(frame);

   using cleanup = deferCleanup(() => {
      OfflineRecovery.pendingTasks.clear();
      stubs.restore();
   });

   window.innerHeight = 1000;
   parent.getBoundingClientRect = () => ({ left: 0, top: 0, right: 1000, bottom: 1000, width: 1000, height: 1000 });
   markerEl.getBoundingClientRect = () => ({ left: 490, top: 600, right: 510, bottom: 620, width: 20, height: 20 });
   tooltipEl.offsetParent = parent;
   tooltipEl.style.left = '0px';
   tooltipEl.style.top = '0px';
   tooltipEl.after = (element) => {
      tooltipEl.nextElementSibling = element;
   };
   tooltipEl.getBoundingClientRect = () => {
      const width = 300;
      const height = frame.style.display === 'none' ? 100 : 250;
      const left = Number.parseFloat(tooltipEl.style.left);
      const top = Number.parseFloat(tooltipEl.style.top);
      return { left, top, right: left + width, bottom: top + height, width, height };
   };
   frame.dispatchEvent = (event) => {
      assert.equal(event.bubbles, true);
      tooltipEl.dispatchEvent(event);
   };

   const api = TooltipController.createTooltipController({
      tooltipEl,
      mapInner: parent,
   });
   api.open(markerEl, [{ type: ItemType.ANIMAL, species: AFRICAN_LION }]);

   const onlineTop = tooltipEl.style.top;
   assert.equal(tooltipEl.getBoundingClientRect().bottom + PositionFragment.GAP, markerEl.getBoundingClientRect().top);

   let layoutChanges = 0;
   tooltipEl.addEventListener(RecoverableImage.VISIBILITY_CHANGE_EVENT, () => {
      layoutChanges += 1;
   });
   image.dispatchEvent(new Event('load'));
   assert.equal(layoutChanges, 0);
   assert.equal(tooltipEl.style.top, onlineTop);

   image.dispatchEvent(new Event('error'));
   assert.equal(frame.style.display, 'none');
   assert.equal(tooltipEl.getBoundingClientRect().height, 100);
   assert.equal(tooltipEl.getBoundingClientRect().bottom + PositionFragment.GAP, markerEl.getBoundingClientRect().top);
   assert.equal(Number.parseFloat(tooltipEl.nextElementSibling.style.top), tooltipEl.getBoundingClientRect().bottom);

   OfflineRecovery.retryPending();
   image.dispatchEvent(new Event('load'));
   assert.equal(frame.style.display, '');
   assert.equal(tooltipEl.style.top, onlineTop);
   assert.equal(tooltipEl.getBoundingClientRect().bottom + PositionFragment.GAP, markerEl.getBoundingClientRect().top);

   api.close();
});


test('Test_CreateTooltipController_TestStationaryPointerAfterSelection_ExpectSelectedLabel', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.other.listeners.mouseenter({});

   assert.equal(setup.visibleLabel(), ENTRANCE_RESTROOM);

   setup.other.listeners.mouseleave(AWAY);

   assert.equal(setup.visibleLabel(), ENTRANCE_RESTROOM);
});


test('Test_CreateTooltipController_TestFirstPointerMoveOverOtherMarker_ExpectHoveredLabel', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.other.listeners.mouseenter({});
   setup.other.listeners.mousemove({});

   assert.equal(setup.visibleLabel(), AFRICAN_LION);
});


test('Test_CreateTooltipController_TestHoverOtherMarkerAfterSelection_ExpectSelectedLabelRestored', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.other.listeners.mouseenter({});
   setup.other.listeners.mousemove({});
   setup.dispatchDocument(EVENT_MOUSE_MOVE);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);

   setup.other.listeners.mouseleave(AWAY);

   assert.equal(setup.visibleLabel(), ENTRANCE_RESTROOM);
});


test('Test_CreateTooltipController_TestLeaveHoveredLabelAfterSelection_ExpectSelectedLabelRestored', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.dispatchDocument(EVENT_MOUSE_MOVE);
   setup.move(setup.other);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);

   setup.other.listeners.mouseleave(IN_GAP);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);

   setup.dispatchDocument('pointermove', IN_GAP);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);

   setup.dispatchDocument('pointermove', AWAY);
   assert.equal(setup.visibleLabel(), ENTRANCE_RESTROOM);
});


test('Test_CreateTooltipController_TestMoveOverSelectedMarkerAfterSelection_ExpectSelectedLabel', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.selected.listeners.mousemove({});
   setup.selected.listeners.mouseleave(AWAY);

   assert.equal(setup.visibleLabel(), ENTRANCE_RESTROOM);

   setup.move(setup.other);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);
});


test('Test_CreateTooltipController_TestDismissSelectedLabelAfterHover_ExpectHidden', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.dispatchDocument(EVENT_MOUSE_MOVE);
   setup.move(setup.other);
   setup.dispatchDocument('keydown', { key: 'Escape' });
   setup.other.listeners.mouseleave(AWAY);

   assert.equal(setup.visibleLabel(), null);

   setup.move(setup.other);
   assert.equal(setup.visibleLabel(), AFRICAN_LION);
   setup.other.listeners.mouseleave(AWAY);
   assert.equal(setup.visibleLabel(), null);
});


test('Test_CreateTooltipController_TestOutsideClickDuringHover_ExpectNoRestoredLabel', () => {
   const setup = _setupSelectedLabel();
   using cleanup = deferCleanup(setup.restore);

   setup.dispatchDocument(EVENT_MOUSE_MOVE);
   setup.move(setup.other);
   setup.dispatchDocument('click');
   setup.other.listeners.mouseleave(AWAY);

   assert.equal(setup.visibleLabel(), null);
});


test('Test_CreateTooltipController_TestOpenAndChangeSpeciesBelowScreen_ExpectPageRevealsPopup', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const scrolls = [];
   let bottom = 300;

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   window.innerHeight = 375;
   window.scrollBy = (x, y) => scrolls.push([x, y]);
   tooltipEl.getBoundingClientRect = () => ({ left: 0, top: bottom - 250, right: 318, bottom, width: 318, height: 250 });

   const api = _createApi(tooltipEl);
   const markerEl = document.createElement('div');
   const items = [
      { type: ItemType.ANIMAL, species: AFRICAN_LION },
      { type: ItemType.RESTAURANT, name: PEAKS_CAFE },
   ];

   bottom = 483;
   api.open(markerEl, items);

   assert.deepEqual(scrolls, [[0, 120]]);
   assert.equal(stubs.positions.length, 1);

   api.close();
   scrolls.length = 0;
   bottom = 300;
   api.open(markerEl, items);

   assert.deepEqual(scrolls, []);

   stubs.positions.length = 0;
   bottom = 387;
   stubs.getOnIndexChange()(Position.SECOND);

   assert.deepEqual(stubs.positions, [[tooltipEl, markerEl]]);
   assert.deepEqual(scrolls, [[0, 24]]);
});


test('Test_CreateTooltipController_TestRepositionAndReveal_ExpectOnlyOpenPopupRevealed', () => {
   const stubs = _stubTooltipDeps();
   const tooltipEl = document.createElement('div');
   const scrolls = [];

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   window.innerHeight = 375;
   window.scrollBy = (x, y) => scrolls.push([x, y]);
   let bottom = 300;
   tooltipEl.getBoundingClientRect = () => ({ left: 0, top: bottom - 250, right: 318, bottom, width: 318, height: 250 });

   const api = _createApi(tooltipEl);
   api.open(document.createElement('div'), [{ type: ItemType.ANIMAL, species: AFRICAN_LION }]);

   bottom = 507;
   api.reposition();
   assert.deepEqual(scrolls, []);

   api.repositionAndReveal();
   assert.deepEqual(scrolls, [[0, 144]]);

   api.close();
   api.repositionAndReveal();
   assert.deepEqual(scrolls, [[0, 144]]);
});
