import assert from 'node:assert/strict';
import test from 'node:test';

import { ExploreEventView } from '../../../scripts/updates/exploreEventView.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_09_08 = VisitDateValidator.isoDateString(2026, 9, 8);
const DATE_2026_09_09 = VisitDateValidator.isoDateString(2026, 9, 9);

installDomTestHooks();


test('Test_CreateEventCard_TestActive_ExpectVisibleCard', () => {
   const name = 'Fireworks';
   const description = 'Night show';

   const card = ExploreEventView.createEventCard({
      name,
      start_date: DATE_2026_09_08,
      end_date: DATE_2026_09_08,
      description,
   }, true);

   assert.equal(card.className, 'explore-update-card explore-event-card');
   assert.equal(card.hidden, false);
   assert.match(card.textContent, new RegExp(name));
   assert.match(card.textContent, new RegExp(description));
   assert.equal(card.querySelector('.explore-event-date-range').tagName.toLowerCase(), 'span');
   assert.equal(card.querySelector('.explore-update-description').textContent, description);
   assert.equal(card.querySelector('img').src, '../images/details/events/fireworks.png');
   assert.equal(card.querySelector('img').alt, name);
   assert.deepEqual(card.children.map((child) => child.tagName), ['h3', 'img', 'div', 'p']);
});


test('Test_CreateEventCard_TestInactive_ExpectHidden', () => {
   const name = 'Talk';

   const card = ExploreEventView.createEventCard({
      name,
      start_date: DATE_2026_09_09,
      end_date: DATE_2026_09_09,
   }, false);

   assert.equal(card.hidden, true);
});
