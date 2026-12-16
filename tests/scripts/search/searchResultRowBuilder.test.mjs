import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SearchResultRowBuilder } from '../../../scripts/search/searchResultRowBuilder.js';
import { SearchResultPresenter } from '../../../scripts/search/searchResultPresenter.js';
import { AttractionSelectorModel } from '../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { StoredSelectionNormalizer } from '../../../scripts/itinerary/selectors/base/storedSelectionNormalizer.js';
import { Strings } from '../../../scripts/strings.js';
import { ItemButtonName } from '../../../scripts/shared/itemButtonName.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { NewTabLink } from '../../../scripts/shared/newTabLink.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


test('Test_GetRowTitle_TestPresentation_ExpectCombined', () => {
   const original = SearchResultPresenter.getSearchResultPresentation;
   const title = AFRICAN_LION;
   const suffix = ' (Yard)';
   SearchResultPresenter.getSearchResultPresentation = () => ({
      getTitle: () => title,
      getTitleSuffix: () => suffix,
      getSubtitle: () => 'Savanna',
   });

   using cleanup = deferCleanup(() => {
      SearchResultPresenter.getSearchResultPresentation = original;
   });

   const rowTitle = SearchResultRowBuilder.getRowTitle({});

   assert.equal(rowTitle, `${title}${suffix}`);
});


test('Test_GetRowSubtitle_TestPresentation_ExpectSubtitle', () => {
   const original = SearchResultPresenter.getSearchResultPresentation;
   const subtitle = 'Savanna';
   SearchResultPresenter.getSearchResultPresentation = () => ({
      getTitle: () => AFRICAN_LION,
      getTitleSuffix: () => '',
      getSubtitle: () => subtitle,
   });

   using cleanup = deferCleanup(() => {
      SearchResultPresenter.getSearchResultPresentation = original;
   });

   const rowSubtitle = SearchResultRowBuilder.getRowSubtitle({});

   assert.equal(rowSubtitle, subtitle);
});


test('Test_CreateResultText_TestWithSubtitle_ExpectLeftColumn', () => {
   const originalTitle = SearchResultRowBuilder.getRowTitle;
   const originalSubtitle = SearchResultRowBuilder.getRowSubtitle;
   const title = 'Title';
   const subtitle = 'Subtitle';
   SearchResultRowBuilder.getRowTitle = () => title;
   SearchResultRowBuilder.getRowSubtitle = () => subtitle;

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowTitle = originalTitle;
      SearchResultRowBuilder.getRowSubtitle = originalSubtitle;
   });

   const left = SearchResultRowBuilder.createResultText({});

   assert.equal(left.className, 'animal-result-left');
   assert.equal(left.children.at(Position.FIRST).textContent, title);
   assert.equal(left.children.at(Position.SECOND).textContent, subtitle);
});


test('Test_CreateResultContent_TestRenderer_ExpectRendered', () => {
   const originalGet = SearchResultRowBuilder.getRowLeftRenderers;
   const originalText = SearchResultRowBuilder.createResultText;
   const species = AFRICAN_LION;
   SearchResultRowBuilder.getRowLeftRenderers = () => ({
      [ItemType.ANIMAL]: (row) => {
         const el = document.createElement('div');
         el.className = 'rendered';
         el.textContent = row.species;
         return el;
      },
   });
   SearchResultRowBuilder.createResultText = () => {
      const el = document.createElement('div');
      el.className = 'fallback';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowLeftRenderers = originalGet;
      SearchResultRowBuilder.createResultText = originalText;
   });

   const content = SearchResultRowBuilder.createResultContent({
      type: ItemType.ANIMAL,
      species,
   });

   assert.equal(content.className, 'rendered');
});


test('Test_CreateResultContent_TestUnknown_ExpectFallback', () => {
   const originalGet = SearchResultRowBuilder.getRowLeftRenderers;
   const originalText = SearchResultRowBuilder.createResultText;
   SearchResultRowBuilder.getRowLeftRenderers = () => ({});
   SearchResultRowBuilder.createResultText = () => {
      const el = document.createElement('div');
      el.className = 'fallback';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowLeftRenderers = originalGet;
      SearchResultRowBuilder.createResultText = originalText;
   });

   const content = SearchResultRowBuilder.createResultContent({ type: 'unknown' });

   assert.equal(content.className, 'fallback');
});


test('Test_RowLeftRenderers_TestLinkedTypes_ExpectTitleHrefGetters', () => {
   const renderers = SearchResultRowBuilder.getRowLeftRenderers();
   const attraction = {
      type: ItemType.ATTRACTION,
      info_link: 'https://attraction.example',
   };
   const wildEncounter = {
      type: ItemType.WILD_ENCOUNTER,
      link: 'https://wild.example',
   };

   const attractionTitle = renderers[ItemType.ATTRACTION](attraction)
      .querySelector('.species-link');
   const wildEncounterTitle = renderers[ItemType.WILD_ENCOUNTER](wildEncounter)
      .querySelector('.species-link');

   assert.equal(attractionTitle.getAttribute('href'), attraction.info_link);
   assert.equal(attractionTitle.target, NewTabLink.TARGET);
   assert.equal(wildEncounterTitle.getAttribute('href'), wildEncounter.link);
   assert.equal(wildEncounterTitle.target, NewTabLink.TARGET);
});


test('Test_CreateSearchResultItem_TestFocusClick_ExpectCallback', () => {
   const originalContent = SearchResultRowBuilder.createResultContent;
   const row = { id: 1 };
   const focused = [];
   SearchResultRowBuilder.createResultContent = () => {
      const el = document.createElement('div');
      el.className = 'content';
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.createResultContent = originalContent;
   });

   const item = SearchResultRowBuilder.createSearchResultItem(row, (nextRow) => {
      focused.push(nextRow);
   });
   item.children.at(Position.SECOND).listeners.click({ stopPropagation() {} });

   assert.equal(item.className, 'animal-result');
   assert.equal(item.children.at(Position.SECOND).textContent, Strings.common.viewOnMap);
   assert.deepEqual(focused, [row]);
});


test('Test_CreateFocusButton_TestRowTitle_ExpectAriaWithTitle', () => {
   const originalTitle = SearchResultRowBuilder.getRowTitle;
   const title = AFRICAN_LION;
   SearchResultRowBuilder.getRowTitle = () => title;

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.getRowTitle = originalTitle;
   });

   const button = SearchResultRowBuilder.createFocusButton({ id: 1 }, () => {});

   assert.equal(button.getAttribute('aria-label'), ItemButtonName.fromLabel(Strings.common.viewOnMap, title));
});


test('Test_CreateSearchResultsFragment_TestRows_ExpectChildren', () => {
   const originalItem = SearchResultRowBuilder.createSearchResultItem;
   const firstId = 'a';
   const rows = [{ id: firstId }, { id: 'b' }];
   SearchResultRowBuilder.createSearchResultItem = (row) => {
      const el = document.createElement('div');
      el.textContent = row.id;
      return el;
   };

   using cleanup = deferCleanup(() => {
      SearchResultRowBuilder.createSearchResultItem = originalItem;
   });

   const fragment = SearchResultRowBuilder.createSearchResultsFragment(rows, () => {});

   assert.equal(fragment.children.length, rows.length);
   assert.equal(fragment.children.at(Position.FIRST).textContent, firstId);
});
