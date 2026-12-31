import assert from 'node:assert/strict';
import test from 'node:test';

import { InlineZooMapLoader } from '../../../scripts/map/inlineZooMapLoader.js';
import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_GetZooMapMount_TestMissing_ExpectNull', () => {
   const mount = InlineZooMapLoader.getZooMapMount();

   assert.equal(mount, null);
});


test('Test_GetZooMapMountAndMountedSvg_TestDom_ExpectNodes', () => {
   const mount = document.createElement('div');
   mount.id = 'zooMapMount';
   const svg = document.createElement('svg');
   mount.querySelector = (selector) => (selector === 'svg' ? svg : null);
   const originalGet = document.getElementById;
   document.getElementById = (id) => (id === mount.id ? mount : null);

   using cleanup = deferCleanup(() => {
      document.getElementById = originalGet;
   });

   const foundMount = InlineZooMapLoader.getZooMapMount();
   const foundSvg = InlineZooMapLoader.getMountedSvg(mount);

   assert.equal(foundMount, mount);
   assert.equal(foundSvg, svg);
   assert.equal(InlineZooMapLoader.getMountedSvg(null), null);
});


test('Test_MapSize_TestViewBox_ExpectWidthAndHeight', () => {
   const svg = document.createElement('svg');

   svg.setAttribute('viewBox', '0 0 4096 2665');

   assert.deepEqual(InlineZooMapLoader.mapSize(svg), { width: 4096, height: 2665 });
});


test('Test_ConfigureInlineSvg_TestAttributes_ExpectSized', () => {
   const svg = document.createElement('svg');

   const configured = InlineZooMapLoader.configureInlineSvg(svg);

   assert.equal(configured.getAttribute('width'), '100%');
   assert.equal(configured.getAttribute('height'), '100%');
   assert.equal(configured.getAttribute('preserveAspectRatio'), 'xMidYMid slice');
});


test('Test_FetchZooMapSvgText_TestFetch_ExpectCachedText', async () => {
   const originalFetch = globalThis.fetch;
   const originalCache = InlineZooMapLoader.cachedSvgTextPromise;
   const svgText = '<svg></svg>';
   let calls = 0;
   globalThis.fetch = async (url) => {
      calls += 1;
      assert.equal(url, InlineZooMapLoader.ZOO_MAP_SVG_URL);
      return {
         ok: true,
         text: async () => svgText,
      };
   };
   InlineZooMapLoader.cachedSvgTextPromise = null;

   using cleanup = deferCleanup(() => {
      globalThis.fetch = originalFetch;
      InlineZooMapLoader.cachedSvgTextPromise = originalCache;
   });

   const first = await InlineZooMapLoader.fetchZooMapSvgText();
   const second = await InlineZooMapLoader.fetchZooMapSvgText();

   assert.equal(first, svgText);
   assert.equal(second, svgText);
   assert.equal(calls, Position.SECOND);
});


test('Test_MountInlineSvg_TestMount_ExpectInnerHtmlAndSvg', async () => {
   const originalFetch = InlineZooMapLoader.fetchZooMapSvgText;
   const svgMarkup = '<svg id="map"></svg>';
   const mapId = 'map';
   InlineZooMapLoader.fetchZooMapSvgText = async () => svgMarkup;
   const mount = document.createElement('div');
   mount.querySelector = (selector) => (
      selector === 'svg' ? { id: mapId } : null
   );

   using cleanup = deferCleanup(() => {
      InlineZooMapLoader.fetchZooMapSvgText = originalFetch;
   });

   const svg = await InlineZooMapLoader.mountInlineSvg(mount);

   assert.equal(mount.innerHTML, svgMarkup);
   assert.equal(svg.id, mapId);
});


test('Test_FetchZooMapSvgText_TestFailedResponse_ExpectClearsCacheReportsFailureAndThrows', async () => {
   const originalFetch = globalThis.fetch;
   const originalCache = InlineZooMapLoader.cachedSvgTextPromise;
   const originalReportFailure = ConnectionStatus.reportFailure;
   let failureCount = 0;
   InlineZooMapLoader.cachedSvgTextPromise = null;
   ConnectionStatus.reportFailure = () => {
      failureCount += 1;
   };
   globalThis.fetch = async () => ({
      ok: false,
      status: 500,
      text: async () => '',
   });

   using cleanup = deferCleanup(() => {
      globalThis.fetch = originalFetch;
      InlineZooMapLoader.cachedSvgTextPromise = originalCache;
      ConnectionStatus.reportFailure = originalReportFailure;
   });

   await assert.rejects(() => InlineZooMapLoader.fetchZooMapSvgText());

   assert.equal(InlineZooMapLoader.cachedSvgTextPromise, null);
   assert.equal(failureCount, 1);
});
