import assert from 'node:assert/strict';
import test from 'node:test';

import { SearchResultRowBuilder } from '../../../scripts/search/searchResultRowBuilder.js';
import { SearchResultPresenter } from '../../../scripts/search/searchResultPresenter.js';
import { AttractionSelectorModel } from '../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { StoredSelectionNormalizer } from '../../../scripts/itinerary/selectors/base/storedSelectionNormalizer.js';
import { Strings } from '../../../scripts/strings.js';
import { ItemButtonName } from '../../../scripts/shared/itemButtonName.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_GetRowTitle_TestPresentation_ExpectCombined', () => {
   const original = SearchResultPresenter.getSearchResultPresentation;
   const title = 'African Lion';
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
      getTitle: () => 'African Lion',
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
   const species = 'African Lion';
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


test('Test_OpenLinks_TestPresence_ExpectWindowOpen', () => {
   const opens = [];
   const originalOpen = window.open;
   const originalNormalize = StoredSelectionNormalizer.normalizeStoredLink;
   const originalAttractionLink = AttractionSelectorModel.getAttractionInfoLink;
   const wildLink = 'https://wild.example';
   const attractionLink = 'https://attraction.example';
   window.open = (...args) => {
      opens.push(args);
   };
   StoredSelectionNormalizer.normalizeStoredLink = () => wildLink;
   AttractionSelectorModel.getAttractionInfoLink = () => attractionLink;

   using cleanup = deferCleanup(() => {
      window.open = originalOpen;
      StoredSelectionNormalizer.normalizeStoredLink = originalNormalize;
      AttractionSelectorModel.getAttractionInfoLink = originalAttractionLink;
   });

   SearchResultRowBuilder.openWildEncounterLink({});
   SearchResultRowBuilder.openAttractionInfoLink({});

   assert.deepEqual(opens, [
      [wildLink, '_blank'],
      [attractionLink, '_blank'],
   ]);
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
   const title = 'African Lion';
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
