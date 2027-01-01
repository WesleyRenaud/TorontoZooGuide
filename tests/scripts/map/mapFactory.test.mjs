import assert from 'node:assert/strict';
import test from 'node:test';

import { MapCenterHelper } from '../../../scripts/focus/mapCenterHelper.js';
import { MapFactory } from '../../../scripts/map/mapFactory.js';
import { MapRuntimeFactory } from '../../../scripts/map/mapRuntimeFactory.js';
import { MapDataSourceFactory } from '../../../scripts/map/mapDataSourceFactory.js';
import { MapStageController } from '../../../scripts/map/mapStageController.js';
import { MapStore } from '../../../scripts/map/mapStore.js';
import { MapUpdater } from '../../../scripts/map/mapUpdater.js';
import { HoverFragment } from '../../../scripts/markers/hoverFragment.js';
import { MarkerController } from '../../../scripts/markers/markerController.js';
import { SpeciesFragment } from '../../../scripts/overlays/speciesFragment.js';
import { PanzoomAdapter } from '../../../scripts/map/panzoomAdapter.js';
import { AppConfig } from '../../../scripts/config/appConfig.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';


const MAP_WIDTH_PX = 4096;
const MAP_HEIGHT_PX = 2665;
const REPOSITIONED_AND_REVEALED = 'reposition and reveal';


function _mountZooMap() {
   const mount = document.createElement('div');
   const svg = document.createElement('svg');

   mount.id = 'zooMapMount';
   svg.setAttribute('viewBox', `0 0 ${MAP_WIDTH_PX} ${MAP_HEIGHT_PX}`);
   mount.appendChild(svg);
   document.body.appendChild(mount);
   document.getElementById = (id) => (id === mount.id ? mount : null);
}


installDomTestHooks({
   before: _mountZooMap,
});


test('Test_CreateMapRuntime_TestMissingElements_ExpectNull', () => {
   const originalHas = MapRuntimeFactory.hasRequiredRuntimeElements;
   MapRuntimeFactory.hasRequiredRuntimeElements = () => false;

   using cleanup = deferCleanup(() => {
      MapRuntimeFactory.hasRequiredRuntimeElements = originalHas;
   });

   const runtime = MapFactory.createMapRuntime({ mapInner: {} });

   assert.equal(runtime, null);
});


test('Test_CreateMapRuntime_TestWiredDeps_ExpectRuntimeParts', ({ mock }) => {
   const originalHas = MapRuntimeFactory.hasRequiredRuntimeElements;
   const originalPanzoom = PanzoomAdapter.createPanzoom;
   const originalStore = MapStore.createMapStore;
   const originalSources = MapDataSourceFactory.createDataSources;
   const originalHover = HoverFragment.createHoverTooltip;
   const originalSpecies = SpeciesFragment.initSpeciesOverlay;
   const originalTooltip = MapRuntimeFactory.createMapTooltip;
   const originalLabels = MapRuntimeFactory.initMapLabels;
   const originalMarkers = MarkerController.createMarkerLayer;
   const originalFocus = MapRuntimeFactory.createMapFocus;
   const originalUpdater = MapUpdater.createMapUpdater;
   const originalRepositioner = MapRuntimeFactory.createTooltipRepositioner;
   const originalObserver = globalThis.ResizeObserver;
   const labelInits = [];
   const checkbox = { id: 'labels' };
   const repositioned = 'repositioned';
   let resizeMap = null;
   let openMarker = null;
   const revealed = [];
   const optionUpdates = [];
   let repositionCount = 0;

   window.innerWidth = 844;

   globalThis.ResizeObserver = class ResizeObserver {
      constructor(callback) {
         resizeMap = callback;
      }

      observe() {}
   };

   MapRuntimeFactory.hasRequiredRuntimeElements = () => true;
   PanzoomAdapter.createPanzoom = (el, options) => {
      const frame = MapStageController.frameFor(el.parentElement);
      assert.equal(options.contain, AppConfig.DEFAULT_MAP_CONTAIN);
      assert.equal(options.startX, frame.left);
      assert.equal(options.startY, frame.top);
      assert.equal(el.id, 'mapStage');
      return {
         panzoom: true,
         el,
         getScale: () => 1,
         pan() {},
         setOptions(options) {
            optionUpdates.push(options);
         },
      };
   };
   MapStore.createMapStore = () => ({ store: true });
   MapDataSourceFactory.createDataSources = (store) => ({ sources: true, store });
   HoverFragment.createHoverTooltip = () => ({ hover: true });
   SpeciesFragment.initSpeciesOverlay = () => ({ overlay: true });
   const tooltipPopup = { id: 'tip' };
   MapRuntimeFactory.createMapTooltip = () => ({ tooltip: true, tooltipEl: tooltipPopup, getOpenMarker: () => openMarker,
      reposition: () => { revealed.push(['reposition']); },
      repositionAndReveal: () => { revealed.push([REPOSITIONED_AND_REVEALED]); },
   });
   MapRuntimeFactory.initMapLabels = (labelsCheckbox) => {
      labelInits.push(labelsCheckbox);
   };
   MarkerController.createMarkerLayer = () => ({ markers: true });
   MapRuntimeFactory.createMapFocus = () => ({ focus: true });
   MapUpdater.createMapUpdater = (options) => ({ updater: true, options });
   MapRuntimeFactory.createTooltipRepositioner = () => () => {
      repositionCount += 1;
      return repositioned;
   };
   mock.method(MapCenterHelper, 'centerMarkerWithContain', (...args) => {
      revealed.push(['center', ...args]);
   });
   mock.method(MapCenterHelper, 'uncoverMarker', (...args) => {
      revealed.push(['uncover', ...args]);
   });

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
      MapRuntimeFactory.hasRequiredRuntimeElements = originalHas;
      PanzoomAdapter.createPanzoom = originalPanzoom;
      MapStore.createMapStore = originalStore;
      MapDataSourceFactory.createDataSources = originalSources;
      HoverFragment.createHoverTooltip = originalHover;
      SpeciesFragment.initSpeciesOverlay = originalSpecies;
      MapRuntimeFactory.createMapTooltip = originalTooltip;
      MapRuntimeFactory.initMapLabels = originalLabels;
      MarkerController.createMarkerLayer = originalMarkers;
      MapRuntimeFactory.createMapFocus = originalFocus;
      MapUpdater.createMapUpdater = originalUpdater;
      MapRuntimeFactory.createTooltipRepositioner = originalRepositioner;
   });

   const parent = document.createElement('div');
   const mapInner = document.createElement('div');
   mapInner.clientWidth = 2000;
   mapInner.clientHeight = 800;
   parent.appendChild(mapInner);

   const runtime = MapFactory.createMapRuntime({
      mapInner,
      tooltipEl: { id: 'tip' },
      hoverTooltipEl: { id: 'hover' },
      showMapLabelsCheckbox: checkbox,
   });

   assert.equal(runtime.panzoom.panzoom, true);
   assert.equal(runtime.store.store, true);
   assert.equal(runtime.sources.sources, true);
   assert.equal(runtime.hover.hover, true);
   assert.equal(runtime.tooltip.tooltip, true);
   assert.equal(runtime.markers.markers, true);
   assert.equal(runtime.focus.focus, true);
   assert.equal(runtime.updater.updater, true);
   resizeMap();

   window.innerWidth = 800;
   resizeMap();
   assert.deepEqual(revealed, []);

   openMarker = document.createElement('div');
   window.innerWidth = 390;
   resizeMap();
   window.innerWidth = 844;
   resizeMap();

   const center = ['center', runtime.panzoom, openMarker, parent];
   const placement = [center, center, [REPOSITIONED_AND_REVEALED], ['uncover', runtime.panzoom, openMarker, parent, tooltipPopup, mapInner]];
   assert.deepEqual(revealed, [...placement, ...placement]);

   resizeMap();
   assert.deepEqual(revealed, [...placement, ...placement]);

   const previousCount = repositionCount;
   resizeMap();
   assert.equal(repositionCount, previousCount + 1);
   const stage = mapInner.querySelector(`#${MapStageController.STAGE_ID}`);
   const axisLock = { disableXAxis: true, disableYAxis: false };
   assert.deepEqual(optionUpdates.at(-1), axisLock);
   optionUpdates.length = 0;
   stage.dispatchEvent(new Event('panzoomzoom'));
   assert.deepEqual(optionUpdates, [axisLock]);
   optionUpdates.length = 0;
   stage.dispatchEvent(new Event('panzoomreset'));
   assert.deepEqual(optionUpdates, [axisLock]);
   assert.equal(runtime.repositionTooltips(), repositioned);
   assert.deepEqual(labelInits, [checkbox]);
});
