import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { UpdateOptions } from '../../../../../scripts/consoleOperations/updates/controllers/updateOptions.js';
import { UpdateOptionsFormatter } from '../../../../../scripts/consoleOperations/updates/controllers/updateOptionsFormatter.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_03_01 = VisitDateValidator.isoDateString(2026, 3, 1);

installDomTestHooks();


test('Test_LoadActiveUpdates_TestResponse_ExpectUpdatesArray', async () => {
   const updates = [{ title: 'A' }, { title: 'B' }];
   const original = ConsoleOperationsClient.getActiveUpdateOptions;
   ConsoleOperationsClient.getActiveUpdateOptions = async () => ({ updates });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getActiveUpdateOptions = original;
   });

   const loaded = await UpdateOptions.loadActiveUpdates();

   assert.deepEqual(loaded, updates);
});


test('Test_LoadActiveUpdates_TestMissingUpdates_ExpectEmptyArray', async () => {
   const original = ConsoleOperationsClient.getActiveUpdateOptions;
   ConsoleOperationsClient.getActiveUpdateOptions = async () => ({});

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getActiveUpdateOptions = original;
   });

   const loaded = await UpdateOptions.loadActiveUpdates();

   assert.deepEqual(loaded, []);
});


test('Test_PopulateUpdateDropdown_TestDiv_ExpectNoOp', () => {
   const original = UpdateOptionsFormatter.createPlaceholderOption;
   let called = false;
   UpdateOptionsFormatter.createPlaceholderOption = () => {
      called = true;
      return document.createElement('option');
   };

   using cleanup = deferCleanup(() => {
      UpdateOptionsFormatter.createPlaceholderOption = original;
   });

   UpdateOptions.populateUpdateDropdown(document.createElement('div'), [{ title: 'A' }]);

   assert.equal(called, false);
});


test('Test_PopulateUpdateDropdown_TestNull_ExpectNoOp', () => {
   const original = UpdateOptionsFormatter.createPlaceholderOption;
   let called = false;
   UpdateOptionsFormatter.createPlaceholderOption = () => {
      called = true;
      return document.createElement('option');
   };

   using cleanup = deferCleanup(() => {
      UpdateOptionsFormatter.createPlaceholderOption = original;
   });

   UpdateOptions.populateUpdateDropdown(null, [{ title: 'A' }]);

   assert.equal(called, false);
});


test('Test_PopulateUpdateDropdown_TestUpdates_ExpectOptions', () => {
   const title = 'Carousel Hours';
   const startDate = VisitDateValidator.isoDateString(2026, 1, 1);
   const endDate = VisitDateValidator.isoDateString(2026, 2, 1);
   const description = 'Shorter hours';
   const type = 'attraction';
   const update = {
      title,
      start_date: startDate,
      end_date: endDate,
      description,
      type,
   };
   const label = `label:${title}`;
   const selectEl = document.createElement('select');
   const originalLabel = UpdateOptionsFormatter.formatUpdateOptionLabel;
   UpdateOptionsFormatter.formatUpdateOptionLabel = (item) => `label:${item.title}`;

   using cleanup = deferCleanup(() => {
      UpdateOptionsFormatter.formatUpdateOptionLabel = originalLabel;
   });

   UpdateOptions.populateUpdateDropdown(selectEl, [update]);

   const placeholder = selectEl.children.at(Position.FIRST);
   const option = selectEl.children.at(Position.LAST);
   assert.equal(selectEl.children.length, 2);
   assert.equal(placeholder.textContent, Strings.placeholders.update);
   assert.equal(option.textContent, label);
   assert.equal(option.value, JSON.stringify({ title, startDate }));
   assert.equal(option.dataset.title, title);
   assert.equal(option.dataset.startDate, startDate);
   assert.equal(option.dataset.description, description);
   assert.equal(option.dataset.type, type);
   assert.equal(option.dataset.endDate, endDate);
});


test('Test_GetSelectedUpdateIdentity_TestSelectedOption_ExpectFields', () => {
   const title = 'Notice';
   const startDate = DATE_2026_03_01;
   const option = document.createElement('option');
   option.dataset.title = title;
   option.dataset.startDate = startDate;
   const selectEl = {
      selectedOptions: [option],
   };

   const identity = UpdateOptions.getSelectedUpdateIdentity(selectEl);

   assert.deepEqual(identity, { title, startDate });
});


test('Test_GetSelectedUpdateData_TestSelectedOption_ExpectFields', () => {
   const title = 'Notice';
   const startDate = DATE_2026_03_01;
   const description = 'Desc';
   const type = 'general';
   const endDate = VisitDateValidator.isoDateString(2026, 3, 10);
   const option = document.createElement('option');
   option.dataset.title = title;
   option.dataset.startDate = startDate;
   option.dataset.description = description;
   option.dataset.type = type;
   option.dataset.endDate = endDate;
   const selectEl = {
      selectedOptions: [option],
   };

   const data = UpdateOptions.getSelectedUpdateData(selectEl);

   assert.deepEqual(data, {
      title,
      startDate,
      description,
      type,
      endDate,
   });
});


test('Test_GetSelectedUpdateIdentity_TestNull_ExpectEmptyFields', () => {
   const selectEl = null;

   const identity = UpdateOptions.getSelectedUpdateIdentity(selectEl);

   assert.deepEqual(identity, {
      title: '',
      startDate: '',
   });
});
