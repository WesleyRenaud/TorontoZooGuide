import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { NewTabLink } from '../../../scripts/shared/newTabLink.js';
import { FormatString } from '../../../scripts/strings/formatString.js';
import { Strings } from '../../../scripts/strings.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const href = 'https://example.test/info';
const text = TestPlaces.attractions.CONSERVATION_CAROUSEL;

installDomTestHooks();


test('Test_WithNewTabHint_TestName_ExpectHintFromKey', () => {
   const result = NewTabLink.withNewTabHint(text);

   assert.equal(result, FormatString.formatString(Strings.common.opensInNewTab, { name: text }));
});


test('Test_Create_TestHrefAndText_ExpectNewTabAnchor', () => {
   const linkEl = NewTabLink.create(href, text);

   assert.equal(linkEl.tagName, 'a');
   assert.equal(linkEl.href, href);
   assert.equal(linkEl.target, NewTabLink.TARGET);
   assert.equal(linkEl.rel, NewTabLink.REL);
   assert.equal(linkEl.textContent, text);
   assert.equal(linkEl.getAttribute('aria-label'), NewTabLink.withNewTabHint(text));
});
