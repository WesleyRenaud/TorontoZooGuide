import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ResultsStatus } from '../../../../../scripts/shared/resultsStatus.js';
import { ResultRenderer } from '../../../../../scripts/itinerary/selectors/base/resultRenderer.js';
import { SelectorResultRowBuilder } from '../../../../../scripts/itinerary/selectors/base/selectorResultRowBuilder.js';
import { SpeciesLinkTitleBuilder } from '../../../../../scripts/animals/speciesLinkTitleBuilder.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const NO_ANIMALS_FOUND = 'No animals found';
const TALK = ' talk';

installDomTestHooks();



function _makeResultsWithStatus() {
   const bodyEl = createDomNode('div', 'itin-card-body');
   const resultsEl = createDomNode('div', 'itin-results');
   const statusEl = createDomNode('div', 'results-status');

   bodyEl.append(resultsEl, statusEl);

   return { resultsEl, statusEl };
}


function _renderRows(resultsEl, rows) {
   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows,
      emptyText: NO_ANIMALS_FOUND,
      getId: (row) => row.id,
      getItemName: (row) => row.name,
      isSelected: () => false,
      renderRowLeft: () => createDomNode('div'),
      onToggle: () => {},
   });
}


test('Test_CreateSelectorThumb_TestPlaceholder_ExpectPlaceholderClass', () => {
   const placeholder = ResultRenderer.createSelectorThumb();

   assert.equal(placeholder.className, 'itin-animal-thumb is-placeholder');
});


test('Test_CreateSelectorThumb_TestImageError_ExpectFallback', () => {
   const imageSrc = '../images/details/animals/lion.png';

   const thumb = ResultRenderer.createSelectorThumb({
      imageSrc,
   });
   const img = thumb.querySelector('.itin-animal-thumb-img');

   assert.equal(img.src, imageSrc);
   img.listeners.error?.();
   assert.equal(thumb.classList.contains('is-placeholder'), true);
});


test('Test_CreateSelectorThumb_TestImage_ExpectDecorativeImage', () => {
   const thumb = ResultRenderer.createSelectorThumb({
      imageSrc: '../images/details/animals/lion.png',
   });

   assert.equal(thumb.querySelector('.itin-animal-thumb-img').alt, '');
});


test('Test_CreateDefaultSelectorRowLeftRenderer_TestImage_ExpectDecorativeImage', () => {
   const render = ResultRenderer.createDefaultSelectorRowLeftRenderer({
      getTitle: (row) => row.name,
      getTitleSuffix: () => TALK,
      getSubtitle: () => 'Africa',
      getImageSrc: () => '../images/details/animals/lion.png',
      getInfoLink: () => null,
   });

   const content = render({ name: 'Lion' });

   assert.equal(content.querySelector('.itin-animal-thumb-img').alt, '');
});


test('Test_CreateSelectorTextColumn_TestSubtitleAndInfoLink_ExpectNodes', () => {
   const title = 'Carousel';
   const subtitle = 'Free';
   const infoLink = 'https://example.com';

   const column = ResultRenderer.createSelectorTextColumn({
      title,
      subtitle,
      infoLink,
   });

   assert.equal(column.querySelector('.animal-result-species')?.textContent, title);
   assert.equal(column.querySelector('.animal-result-exhibit')?.textContent, subtitle);
   assert.equal(column.querySelector('.tooltip-link')?.textContent, Strings.common.moreInfo);
});


test('Test_CreateSelectorTextColumn_TestCustomNodes_ExpectNodes', () => {
   const titleClass = 'custom-title';
   const subtitleClass = 'custom-subtitle';
   const titleNode = document.createElement('div');
   titleNode.className = titleClass;
   titleNode.textContent = 'Custom';
   const subtitleNode = document.createElement('div');
   subtitleNode.className = subtitleClass;

   const column = ResultRenderer.createSelectorTextColumn({
      titleNode,
      subtitleNode,
   });

   assert.ok(column.querySelector(`.${titleClass}`));
   assert.ok(column.querySelector(`.${subtitleClass}`));
});


test('Test_CreateSelectorTextColumn_TestTitleParts_ExpectSpecies', () => {
   const originalParts = SpeciesLinkTitleBuilder.createAnimalTitleLinkElement;
   const species = 'Lion';
   SpeciesLinkTitleBuilder.createAnimalTitleLinkElement = ({ species: value }) => {
      const el = document.createElement('div');
      el.className = 'animal-result-species';
      el.textContent = value;
      return el;
   };

   using cleanup = deferCleanup(() => {
      SpeciesLinkTitleBuilder.createAnimalTitleLinkElement = originalParts;
   });

   const column = ResultRenderer.createSelectorTextColumn({
      titleParts: { species, enclosureName: 'Yard' },
      onTitleClick: () => {},
   });

   assert.equal(column.querySelector('.animal-result-species')?.textContent, species);
});


test('Test_CreateSelectorRowContent_TestThumbAndText_ExpectContent', () => {
   const textClass = 'text-col';
   const textColumnEl = document.createElement('div');
   textColumnEl.className = textClass;

   const content = ResultRenderer.createSelectorRowContent({
      imageSrc: null,
      textColumnEl,
   });

   assert.equal(content.className, 'itin-animal-content');
   assert.ok(content.querySelector('.itin-animal-thumb'));
   assert.ok(content.querySelector(`.${textClass}`));
});


test('Test_CreateDefaultSelectorRowLeftRenderer_TestRow_ExpectContent', () => {
   const name = 'Lion';
   const render = ResultRenderer.createDefaultSelectorRowLeftRenderer({
      getTitle: (row) => row.name,
      getTitleSuffix: () => TALK,
      getSubtitle: () => 'Africa',
      getImageSrc: () => null,
      getInfoLink: () => null,
      onTitleClick: () => {},
      shouldEnableTitleClick: () => true,
   });

   const content = render({ name });

   assert.ok(content.classList.contains('itin-animal-content'));
});


test('Test_RenderSelectorResults_TestRowsAndToggle_ExpectOk', () => {
   const resultsEl = createDomNode('div', 'animal-results');
   const toggled = [];
   const selectedIds = new Set();
   const lionId = 'lion';
   const lionName = AFRICAN_LION;
   const tigerId = 'tiger';
   const tigerName = AMUR_TIGER;
   const rows = [
      { id: lionId, name: lionName },
      { id: tigerId, name: tigerName },
   ];
   const emptyText = NO_ANIMALS_FOUND;

   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows,
      emptyText,
      getId: (row) => row.id,
      getItemName: (row) => row.name,
      isSelected: (id) => selectedIds.has(id),
      renderRowLeft: ResultRenderer.createDefaultSelectorRowLeftRenderer({
         getTitle: (row) => row.name,
         getSubtitle: () => '',
         getImageSrc: () => null,
         getInfoLink: () => null,
      }),
      onToggle: (row) => {
         if (selectedIds.has(row.id)) {
            selectedIds.delete(row.id);
         }
         else {
            selectedIds.add(row.id);
         }
         toggled.push(row.id);
      },
   });

   assert.equal(resultsEl.children.length, rows.length);
   resultsEl.children.at(Position.FIRST).querySelector('.itin-add-btn')?.listeners.click?.({
      stopPropagation() {},
   });
   assert.deepEqual(toggled, [lionId]);
});


test('Test_RenderSelectorResults_TestEmptyRows_ExpectEmptyState', () => {
   const resultsEl = createDomNode('div', 'animal-results');
   const emptyText = NO_ANIMALS_FOUND;

   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows: [],
      emptyText,
      getId: () => '',
      isSelected: () => false,
      renderRowLeft: () => createDomNode('div'),
      onToggle: () => {},
   });

   assert.equal(resultsEl.children.at(Position.FIRST).className, 'itin-empty');
});


test('Test_RenderSelectorResults_TestMissingResultsEl_ExpectNoOp', () => {
   ResultRenderer.renderSelectorResults({
      resultsEl: null,
      rows: [],
      emptyText: 'empty',
      getId: () => '',
      isSelected: () => false,
      renderRowLeft: () => createDomNode('div'),
      onToggle: () => {},
   });
});


test('Test_RenderSelectorResults_TestBeforeToggleAdd_ExpectProceedOrder', () => {
   const resultsEl = createDomNode('div', 'animal-results');
   const proceedCalls = [];
   const confirmed = 'confirmed';
   const toggled = 'toggled';
   const lionId = 'lion';
   const lionName = AFRICAN_LION;

   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows: [{ id: lionId, name: lionName }],
      emptyText: NO_ANIMALS_FOUND,
      getId: (row) => row.id,
      getItemName: (row) => row.name,
      isSelected: () => false,
      renderRowLeft: ResultRenderer.createDefaultSelectorRowLeftRenderer({
         getTitle: (row) => row.name,
         getSubtitle: () => '',
         getImageSrc: () => null,
         getInfoLink: () => null,
      }),
      onToggle: () => {
         proceedCalls.push(toggled);
      },
      onBeforeToggleAdd: ({ proceed }) => {
         proceedCalls.push(confirmed);
         proceed();
      },
   });
   resultsEl.children.at(Position.FIRST).querySelector('.itin-add-btn')?.listeners.click?.({
      stopPropagation() {},
   });

   assert.deepEqual(proceedCalls, [confirmed, toggled]);
});


test('Test_RenderSelectorResults_TestHasRowsFalse_ExpectEmptyViaBuilder', () => {
   const resultsEl = createDomNode('div', 'animal-results');
   const originalHasRows = SelectorResultRowBuilder.hasRows;
   const emptyText = 'None';
   SelectorResultRowBuilder.hasRows = () => false;

   using cleanup = deferCleanup(() => {
      SelectorResultRowBuilder.hasRows = originalHasRows;
   });

   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows: [{ id: 'x' }],
      emptyText,
      getId: () => 'x',
      isSelected: () => false,
      renderRowLeft: () => createDomNode('div'),
      onToggle: () => {},
   });

   assert.equal(resultsEl.children.at(Position.FIRST).textContent, emptyText);
});


test('Test_RenderSelectorResults_TestToggle_ExpectSelectionState', () => {
   const resultsEl = createDomNode('div', 'animal-results');
   const toggled = [];
   const selectedIds = new Set();
   const lionId = 'lion';
   const lionName = AFRICAN_LION;
   const tigerId = 'tiger';
   const tigerName = AMUR_TIGER;
   const rows = [
      { id: lionId, name: lionName },
      { id: tigerId, name: tigerName },
   ];

   ResultRenderer.renderSelectorResults({
      resultsEl,
      rows,
      emptyText: NO_ANIMALS_FOUND,
      getId: (row) => row.id,
      getItemName: (row) => row.name,
      isSelected: (id) => selectedIds.has(id),
      renderRowLeft: ResultRenderer.createDefaultSelectorRowLeftRenderer({
         getTitle: (row) => row.name,
         getSubtitle: () => '',
         getImageSrc: () => null,
         getInfoLink: () => null,
      }),
      onToggle: (row) => {
         if (selectedIds.has(row.id)) {
            selectedIds.delete(row.id);
         }
         else {
            selectedIds.add(row.id);
         }

         toggled.push(row.id);
      },
   });

   assert.equal(resultsEl.children.length, rows.length);
   const firstButton = resultsEl.children.at(Position.FIRST).querySelector('.itin-add-btn');
   assert.equal(firstButton?.textContent, Strings.itinerary.actions.addSymbol);
   firstButton?.listeners.click?.({
      stopPropagation() {},
   });
   assert.deepEqual(toggled, [lionId]);
   assert.equal(firstButton?.textContent, Strings.itinerary.actions.remove);
   assert.equal(firstButton?.classList.contains('is-added'), true);
});


test('Test_RenderSelectorResults_TestRows_ExpectStatusCount', () => {
   const { resultsEl, statusEl } = _makeResultsWithStatus();
   const rows = [
      { id: 'lion', name: AFRICAN_LION },
      { id: 'tiger', name: AMUR_TIGER },
   ];

   _renderRows(resultsEl, rows);
   _renderRows(resultsEl, rows);

   assert.equal(statusEl.textContent, ResultsStatus.buildText(rows.length));

   _renderRows(resultsEl, rows.slice(0, 1));

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.oneResultStatus);

   _renderRows(resultsEl, []);

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.noResultsStatus);
});


test('Test_RenderSelectorResults_TestNoStatusElement_ExpectRenderOnly', () => {
   const resultsEl = createDomNode('div', 'itin-results');
   const rows = [{ id: 'lion', name: AFRICAN_LION }];

   _renderRows(resultsEl, rows);

   assert.equal(resultsEl.children.length, rows.length);
});


test('Test_RenderSelectorResults_TestParentWithoutStatus_ExpectRenderOnly', () => {
   const bodyEl = createDomNode('div', 'itin-card-body');
   const resultsEl = createDomNode('div', 'itin-results');
   const rows = [{ id: 'lion', name: AFRICAN_LION }];

   bodyEl.append(resultsEl);

   _renderRows(resultsEl, rows);

   assert.equal(resultsEl.children.length, rows.length);
});
