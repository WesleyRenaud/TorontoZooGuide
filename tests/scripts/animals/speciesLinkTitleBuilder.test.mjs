import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SpeciesLinkTitleBuilder } from '../../../scripts/animals/speciesLinkTitleBuilder.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { NewTabLink } from '../../../scripts/shared/newTabLink.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


test('Test_CreateSpeciesLinkTitleElement_TestPlainText_ExpectTitleWithoutLinkRole', () => {
   const text = AFRICAN_LION;
   const className = 'animal-title';

   const titleEl = SpeciesLinkTitleBuilder.createSpeciesLinkTitleElement({
      text,
      className,
   });
   const linkEl = titleEl.children.at(Position.FIRST);

   assert.equal(titleEl.className, className);
   assert.equal(titleEl.textContent, text);
   assert.equal(linkEl.classList.contains('species-link'), false);
});


test('Test_CreateSpeciesLinkTitleElement_TestDatasetLink_ExpectSpeciesLink', () => {
   const text = AFRICAN_LION;
   const suffix = ' • Outdoor';

   const titleEl = SpeciesLinkTitleBuilder.createSpeciesLinkTitleElement({
      text,
      dataset: { species: text },
      suffix,
   });
   const linkEl = titleEl.children.at(Position.FIRST);

   assert.equal(linkEl.classList.contains('species-link'), true);
   assert.equal(linkEl.dataset.species, text);
   assert.match(titleEl.textContent, new RegExp(text));
   assert.match(titleEl.textContent, /Outdoor/);
});


test('Test_CreateAnimalTitleLinkElement_TestEnclosureSuffix_ExpectFormattedTitle', () => {
   const species = AFRICAN_LION;
   const enclosureName = 'African Savanna';

   const titleEl = SpeciesLinkTitleBuilder.createAnimalTitleLinkElement({
      species,
      enclosureName,
      onClick: () => {},
   });
   const linkEl = titleEl.children.at(Position.FIRST);

   assert.match(titleEl.textContent, new RegExp(species));
   assert.match(titleEl.textContent, new RegExp(enclosureName));
   assert.equal(linkEl.classList.contains('species-link'), true);
});


test('Test_CreateSpeciesLinkTitleElement_TestHref_ExpectNewTabAnchor', () => {
   const text = TestPlaces.attractions.CONSERVATION_CAROUSEL;
   const href = 'https://example.test/carousel';
   const className = 'itin-panel-name';

   const titleEl = SpeciesLinkTitleBuilder.createSpeciesLinkTitleElement({
      text,
      className,
      href,
   });
   const linkEl = titleEl.children.at(Position.FIRST);

   assert.equal(titleEl.className, className);
   assert.equal(linkEl.tagName, 'a');
   assert.equal(linkEl.href, href);
   assert.equal(linkEl.target, NewTabLink.TARGET);
   assert.equal(linkEl.classList.contains('species-link'), true);
   assert.equal(linkEl.getAttribute('role'), null);
   assert.equal(linkEl.getAttribute('tabindex'), null);
   assert.equal(linkEl.getAttribute('aria-label'), NewTabLink.withNewTabHint(text));
});


test('Test_CreateTooltipTitle_TestNoHref_ExpectPlainTitle', () => {
   const text = 'Greenhouse';

   const title = SpeciesLinkTitleBuilder.createTooltipTitle(text, null);

   assert.deepEqual(title, { text });
});


test('Test_CreateTooltipTitle_TestHref_ExpectHeadingWithNewTabAnchor', () => {
   const text = 'Greenhouse';
   const href = 'https://example.test/greenhouse';

   const title = SpeciesLinkTitleBuilder.createTooltipTitle(text, href);
   const linkEl = title.element.children.at(Position.FIRST);

   assert.equal(title.element.tagName, 'h2');
   assert.equal(title.element.className, 'tooltip-card-title');
   assert.equal(linkEl.tagName, 'a');
   assert.equal(linkEl.href, href);
   assert.equal(linkEl.getAttribute('aria-label'), NewTabLink.withNewTabHint(text));
});
