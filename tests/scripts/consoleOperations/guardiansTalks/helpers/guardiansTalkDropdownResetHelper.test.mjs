import assert from 'node:assert/strict';
import test from 'node:test';

import { GuardiansTalkDropdownResetHelper } from '../../../../../scripts/consoleOperations/guardiansTalks/helpers/guardiansTalkDropdownResetHelper.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_ResetTalkDropdown_TestFilterControllerClear_ExpectDelegates', () => {
   const talkNameEl = document.createElement('select');
   const originalPopulate = ConsoleDropdownPopulator.populateGuardiansTalkDropdown;
   const calls = [];
   ConsoleDropdownPopulator.populateGuardiansTalkDropdown = () => {
      calls.push('populate');
   };

   using cleanup = deferCleanup(() => {
      ConsoleDropdownPopulator.populateGuardiansTalkDropdown = originalPopulate;
   });

   GuardiansTalkDropdownResetHelper.resetTalkDropdown({
      talkNameEl,
      talkLocationFilterController: {
         clear: () => {
            calls.push('clear');
         },
      },
   });

   assert.deepEqual(calls, ['clear']);
});


test('Test_ResetTalkDropdown_TestSelectWithoutFilter_ExpectEmptyPopulate', () => {
   const talkNameEl = document.createElement('select');
   const originalPopulate = ConsoleDropdownPopulator.populateGuardiansTalkDropdown;
   let captured;
   ConsoleDropdownPopulator.populateGuardiansTalkDropdown = (el, talks) => {
      captured = { el, talks };
   };

   using cleanup = deferCleanup(() => {
      ConsoleDropdownPopulator.populateGuardiansTalkDropdown = originalPopulate;
   });

   GuardiansTalkDropdownResetHelper.resetTalkDropdown({ talkNameEl });

   assert.deepEqual(captured, { el: talkNameEl, talks: [] });
});


test('Test_ResetTalkDropdown_TestInputWithoutFilter_ExpectClearsValue', () => {
   const talkNameEl = document.createElement('input');
   talkNameEl.value = 'Keeper Talk';

   GuardiansTalkDropdownResetHelper.resetTalkDropdown({ talkNameEl });

   assert.equal(talkNameEl.value, '');
});
