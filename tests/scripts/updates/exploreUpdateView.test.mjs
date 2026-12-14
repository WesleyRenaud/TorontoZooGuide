import assert from 'node:assert/strict';
import test from 'node:test';

import { ExploreUpdateView } from '../../../scripts/updates/exploreUpdateView.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const LION_EXHIBIT_CLOSED = 'Lion exhibit closed';

installDomTestHooks();


test('Test_CreateUpdateCard_TestUpdate_ExpectCard', () => {
   const type = 'Animal Closure';
   const title = LION_EXHIBIT_CLOSED;
   const description = 'Maintenance';

   const card = ExploreUpdateView.createUpdateCard({
      type,
      title,
      description,
   }, true);

   assert.equal(card.className, 'explore-update-card');
   assert.equal(card.hidden, false);
   assert.match(card.textContent, new RegExp(title));
   assert.match(card.textContent, new RegExp(description));
   assert.match(card.textContent, new RegExp(type));
   assert.equal(card.querySelector('.explore-update-description').textContent, description);
});


test('Test_CreateUpdateCard_TestUpdate_ExpectImageAfterTitle', () => {
   const title = LION_EXHIBIT_CLOSED;

   const card = ExploreUpdateView.createUpdateCard({ title, has_image: true }, true);
   const imageEl = card.querySelector('img');

   assert.equal(imageEl.className, 'explore-event-image');
   assert.equal(imageEl.src, '../images/details/updates/lion-exhibit-closed.png');
   assert.deepEqual(card.children.map((child) => child.tagName), ['div', 'h3', 'img', 'p']);
});


test('Test_CreateUpdateCard_TestUpdateWithoutImage_ExpectNoImage', () => {
   const title = LION_EXHIBIT_CLOSED;

   const card = ExploreUpdateView.createUpdateCard({ title, has_image: false }, true);

   assert.equal(card.querySelector('img'), null);
   assert.deepEqual(card.children.map((child) => child.tagName), ['div', 'h3', 'p']);
});
