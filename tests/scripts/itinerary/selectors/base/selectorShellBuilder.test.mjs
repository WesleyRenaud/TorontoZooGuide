import assert from 'node:assert/strict';
import test from 'node:test';

import { SelectorShellBuilder } from '../../../../../scripts/itinerary/selectors/base/selectorShellBuilder.js';
import { Strings } from '../../../../../scripts/strings.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

const PICK_ANIMALS = 'Pick animals';

installDomTestHooks();


test('Test_BuildSelectorShell_TestDefaults_ExpectShellParts', () => {
   const topTitle = 'Builder';
   const heading = 'Animals';
   const subtitle = PICK_ANIMALS;

   const shell = SelectorShellBuilder.buildSelectorShell({
      topTitle,
      h1: heading,
      subtitle,
   });

   assert.equal(shell.root.className, 'itin-overlay');
   assert.equal(shell.inputEl.placeholder, Strings.itinerary.searchPlaceholder);
   assert.equal(shell.inputEl.id, SelectorShellBuilder.SEARCH_INPUT_ID);
   assert.equal(
      shell.bodyEl.querySelector('label').htmlFor,
      SelectorShellBuilder.SEARCH_INPUT_ID
   );
   assert.equal(
      shell.bodyEl.querySelector('label').textContent,
      Strings.itinerary.searchPlaceholder
   );
   assert.equal(shell.bodyEl.querySelector('label').className, 'sr-only');
   assert.equal(shell.nextButton.textContent, Strings.itinerary.actions.next);
   assert.equal(shell.finishButton.textContent, Strings.itinerary.actions.finish);
   assert.match(shell.root.textContent, new RegExp(heading));
   assert.match(shell.root.textContent, new RegExp(subtitle));
});


test('Test_BuildSelectorShell_TestHideNext_ExpectNullNext', () => {
   const topTitle = 'Builder';
   const heading = 'Done';

   const shell = SelectorShellBuilder.buildSelectorShell({
      topTitle,
      h1: heading,
      subtitle: '',
      hideNextButton: true,
   });

   assert.equal(shell.nextButton, null);
   assert.equal(shell.finishButton.textContent, Strings.itinerary.actions.finish);
});


test('Test_BuildSelectorShell_TestResults_ExpectStatusWithoutLiveResults', () => {
   const shell = SelectorShellBuilder.buildSelectorShell({
      topTitle: 'Builder',
      h1: 'Animals',
      subtitle: PICK_ANIMALS,
   });
   const statusEl = shell.bodyEl.querySelector('.results-status');

   assert.equal(shell.resultsEl.hasAttribute('aria-live'), false);
   assert.equal(statusEl.getAttribute('role'), 'status');
   assert.equal(statusEl.classList.contains('sr-only'), true);
   assert.equal(shell.bodyEl.children.indexOf(statusEl), shell.bodyEl.children.indexOf(shell.resultsEl) + 1);
});
