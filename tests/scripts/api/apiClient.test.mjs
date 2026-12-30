import assert from 'node:assert/strict';
import { afterEach, test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ApiClient } from '../../../scripts/api/apiClient.js';
import { ApiClientHelper } from '../../../scripts/api/apiClientHelper.js';
import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const INTERNAL_SERVER_ERROR = 'Internal Server Error';
const FAILED_TO_FETCH = 'Failed to fetch';

function _mockResponse({
   ok = true,
   status = 200,
   statusText = 'OK',
   text = '{}',
} = {}) {
   return {
      ok,
      status,
      statusText,
      text: async () => text,
   };
}

afterEach(() => {
   delete globalThis.fetch;
});


test('Test_PostJson_TestValidPayload_ExpectParsedResponse', async () => {
   const url = '/set-itinerary';
   const date = VisitDateValidator.isoDateString(2026, 6, 15);
   const animal = TestPlaces.animals.AFRICAN_LION;
   const data = {
      date,
      animals: [animal],
   };
   const success = true;
   globalThis.fetch = async (requestedUrl, options) => {
      assert.equal(requestedUrl, url);
      assert.deepEqual(options, ApiClientHelper.buildJsonRequestOptions(data));

      return _mockResponse({
         text: JSON.stringify({ success }),
      });
   };

   const payload = await ApiClient.postJson(url, data);

   assert.deepEqual(payload, { success });
});


test('Test_PostJson_TestEmptyBody_ExpectEmptyObject', async () => {
   const url = '/clear-itinerary';
   globalThis.fetch = async () => _mockResponse({ text: '   ' });

   const payload = await ApiClient.postJson(url);

   assert.deepEqual(payload, {});
});


test('Test_PostJson_TestInvalidJson_ExpectThrows', async () => {
   const url = '/get-itinerary';
   globalThis.fetch = async () => _mockResponse({ text: '{not-json' });

   const request = ApiClient.postJson(url);

   await assert.rejects(
      request,
      new RegExp(`Invalid JSON response from ${url}`)
   );
});


test('Test_PostJson_TestHttpError_ExpectApiClientErrorMetadata', async () => {
   const url = '/set-itinerary';
   const status = 500;
   const statusText = INTERNAL_SERVER_ERROR;
   const errorMessage = 'Could not save itinerary.';
   const payload = { error: errorMessage };
   globalThis.fetch = async () => _mockResponse({
      ok: false,
      status,
      statusText,
      text: JSON.stringify(payload),
   });

   const request = ApiClient.postJson(url);

   await assert.rejects(
      request,
      (error) => {
         assert.equal(error.name, 'ApiClientError');
         assert.equal(error.message, `${errorMessage} (${url})`);
         assert.equal(error.status, status);
         assert.equal(error.statusText, statusText);
         assert.equal(error.url, url);
         assert.deepEqual(error.payload, payload);
         return true;
      }
   );
});


test('Test_PostJson_TestNetworkFailure_ExpectConnectionMessageShown', async () => {
   const url = '/get-regions';
   const shown = [];
   const originalReportFailure = ConnectionStatus.reportFailure;
   ConnectionStatus.reportFailure = () => { shown.push(true); };
   globalThis.fetch = async () => {
      throw new TypeError(FAILED_TO_FETCH);
   };

   using cleanup = deferCleanup(() => {
      ConnectionStatus.reportFailure = originalReportFailure;
   });

   await assert.rejects(ApiClient.postJson(url), new TypeError(FAILED_TO_FETCH));

   assert.equal(shown.length, 1);
});


test('Test_PostJson_TestSuccess_ExpectConnectionMessageHidden', async () => {
   const url = '/get-regions';
   const hidden = [];
   const originalHide = ConnectionStatus.hide;
   ConnectionStatus.hide = () => { hidden.push(true); };
   globalThis.fetch = async () => _mockResponse({ text: '{}' });

   using cleanup = deferCleanup(() => {
      ConnectionStatus.hide = originalHide;
   });

   await ApiClient.postJson(url);

   assert.equal(hidden.length, 1);
});


test('Test_PostJson_TestHttpError_ExpectConnectionMessageKept', async () => {
   const url = '/get-regions';
   const hidden = [];
   const originalHide = ConnectionStatus.hide;
   ConnectionStatus.hide = () => { hidden.push(true); };
   globalThis.fetch = async () => _mockResponse({
      ok: false,
      status: 500,
      statusText: INTERNAL_SERVER_ERROR,
      text: '{}',
   });

   using cleanup = deferCleanup(() => {
      ConnectionStatus.hide = originalHide;
   });

   await assert.rejects(ApiClient.postJson(url));

   assert.equal(hidden.length, 0);
});
