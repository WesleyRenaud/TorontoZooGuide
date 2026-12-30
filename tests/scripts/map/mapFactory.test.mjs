import assert from 'node:assert/strict';
import test from 'node:test';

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


test('Test_CreateMapRuntime_TestWiredDeps_ExpectRuntimeParts', () => {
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
         setOptions() {},
      };
   };
   MapStore.createMapStore = () => ({ store: true });
   MapDataSourceFactory.createDataSources = (store) => ({ sources: true, store });
   HoverFragment.createHoverTooltip = () => ({ hover: true });
   SpeciesFragment.initSpeciesOverlay = () => ({ overlay: true });
   MapRuntimeFactory.createMapTooltip = () => ({ tooltip: true });
   MapRuntimeFactory.initMapLabels = (labelsCheckbox) => {
      labelInits.push(labelsCheckbox);
   };
   MarkerController.createMarkerLayer = () => ({ markers: true });
   MapRuntimeFactory.createMapFocus = () => ({ focus: true });
   MapUpdater.createMapUpdater = (options) => ({ updater: true, options });
   MapRuntimeFactory.createTooltipRepositioner = () => () => repositioned;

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
   const stage = mapInner.querySelector(`#${MapStageController.STAGE_ID}`);
   stage.dispatchEvent(new Event('panzoomzoom'));
   stage.dispatchEvent(new Event('panzoomreset'));
   assert.equal(runtime.repositionTooltips(), repositioned);
   assert.deepEqual(labelInits, [checkbox]);
});
