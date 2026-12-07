import assert from 'node:assert/strict';
import test from 'node:test';

import { ExploreCardImageHelper } from '../../../scripts/updates/exploreCardImageHelper.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_CreateImageEl_TestName_ExpectEventImageMarkup', () => {
   const name = 'Fireworks';

   const cardEl = document.createElement('article');
   const imageEl = ExploreCardImageHelper.createImageEl('events', name);
   cardEl.appendChild(imageEl);

   assert.equal(imageEl.className, 'explore-event-image');
   assert.equal(imageEl.alt, name);
   assert.equal(imageEl.src, '../images/details/events/fireworks.png');
});


test('Test_CreateImageEl_TestImageError_ExpectImageRemoved', () => {
   const name = 'Notice';

   const cardEl = document.createElement('article');
   const imageEl = ExploreCardImageHelper.createImageEl('updates', name);
   cardEl.appendChild(imageEl);

   assert.equal(imageEl.src, '../images/details/updates/notice.png');

   imageEl.listeners.error();

   assert.equal(cardEl.querySelector('img'), null);
});
