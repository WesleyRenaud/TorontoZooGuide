import assert from 'node:assert/strict';
import test from 'node:test';

import { ApiClient } from '../../../scripts/api/apiClient.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';


const OFFLINE = 'Failed to fetch';


function _installWindow() {
   const originalWindow = globalThis.window;
   const listeners = new Map();
   globalThis.window = {
      addEventListener(type, handler) {
         listeners.set(type, handler);
      },
      removeEventListener(type, handler) {
         if (listeners.get(type) === handler) {
            listeners.delete(type);
         }
      },
   };

   return {
      listeners,
      cleanup: deferCleanup(() => {
         OfflineRecovery.retryPending();
         globalThis.window = originalWindow;
      }),
   };
}


test('Test_RunWithRetry_TestTaskFailsThenOnline_ExpectTaskRetried', async () => {
   const page = _installWindow();
   using cleanup = page.cleanup;
   let attempts = 0;

   await OfflineRecovery.runWithRetry(async () => {
      attempts += 1;
      if (attempts === 1) {
         throw new TypeError(OFFLINE);
      }
   });

   assert.equal(attempts, 1);
   assert.equal(OfflineRecovery.pendingTasks.size, 1);

   page.listeners.get('online')();
   await Promise.resolve();
   await Promise.resolve();

   assert.equal(attempts, 2);
   assert.equal(OfflineRecovery.pendingTasks.size, 0);
   assert.equal(page.listeners.has('online'), false);
});


test('Test_RunWithRetry_TestRetryFailsAgain_ExpectStaysPendingUntilNextRetry', async () => {
   const page = _installWindow();
   using cleanup = page.cleanup;
   let attempts = 0;

   await OfflineRecovery.runWithRetry(async () => {
      attempts += 1;
      if (attempts < 3) {
         throw new TypeError(OFFLINE);
      }
   });

   OfflineRecovery.retryPending();
   await Promise.resolve();
   await Promise.resolve();
   await Promise.resolve();

   assert.equal(attempts, 2);
   assert.equal(OfflineRecovery.pendingTasks.size, 1);
   assert.equal(page.listeners.has('online'), true);

   OfflineRecovery.retryPending();
   await Promise.resolve();
   await Promise.resolve();

   assert.equal(attempts, 3);
   assert.equal(OfflineRecovery.pendingTasks.size, 0);
});


test('Test_PostJson_TestSuccessAfterFailedTask_ExpectPendingTaskRetried', async () => {
   const page = _installWindow();
   const originalFetch = globalThis.fetch;
   using cleanup = deferCleanup(() => {
      globalThis.fetch = originalFetch;
   });
   globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      statusText: 'OK',
      text: async () => '{}',
   });
   let attempts = 0;

   await OfflineRecovery.runWithRetry(async () => {
      attempts += 1;
      if (attempts === 1) {
         throw new TypeError(OFFLINE);
      }
   });
   assert.equal(attempts, 1);

   await ApiClient.postJson('/get-regions');
   await Promise.resolve();
   await Promise.resolve();

   assert.equal(attempts, 2);
   assert.equal(OfflineRecovery.pendingTasks.size, 0);
   assert.equal(page.listeners.has('online'), false);
});


test('Test_RetryPending_TestNothingPending_ExpectNoOp', () => {
   OfflineRecovery.retryPending();

   assert.equal(OfflineRecovery.pendingTasks.size, 0);
});
