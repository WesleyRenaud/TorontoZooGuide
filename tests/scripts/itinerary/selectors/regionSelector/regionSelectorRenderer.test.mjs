import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { RegionSelectorRenderer } from '../../../../../scripts/itinerary/selectors/regionSelector/regionSelectorRenderer.js';
import { RegionSelectorRendererHelper } from '../../../../../scripts/itinerary/selectors/regionSelector/regionSelectorRendererHelper.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../../scripts/strings.js';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';
import { dispatchResultsClick } from '../../../helpers/regionSelectorDom.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const INDOOR_RAINFOREST = 'Indoor Rainforest';

installDomTestHooks();


function _enableActiveElementFocus() {
   const originalCreateElement = document.createElement;

   document.createElement = (tagName) => {
      const element = originalCreateElement(tagName);

      element.focus = () => {
         document.activeElement = element;
      };

      return element;
   };

   document.activeElement = document.body;
}


function _renderAfrica(resultsEl, selectedExhibitNames = new Set()) {
   const regionName = 'Africa';
   const savanna = AFRICA_SAVANNA;
   const rainforest = INDOOR_RAINFOREST;

   RegionSelectorRenderer.renderRegionSelectionView(
      resultsEl,
      [{ name: regionName, exhibits: [savanna, rainforest] }],
      selectedExhibitNames
   );

   return {
      regionName,
      savanna,
      rainforest,
      rows: [...resultsEl.querySelectorAll(RegionSelectorRendererHelper.CHOICE_ROW_SELECTOR)],
   };
}


test('Test_RenderRegionSelectionView_TestMissingResultsEl_ExpectNoOp', () => {
   const regions = [{ name: 'Africa', exhibits: [AFRICA_SAVANNA] }];

   RegionSelectorRenderer.renderRegionSelectionView(null, regions, []);
});


test('Test_RenderRegionSelectionView_TestNoRegions_ExpectEmptyState', () => {
   const resultsEl = createDomNode('div', 'itin-results');

   RegionSelectorRenderer.renderRegionSelectionView(resultsEl, [], []);

   assert.equal(resultsEl.children.length, 1);
   assert.equal(resultsEl.children.at(Position.FIRST).className, 'itin-empty');
   assert.equal(
      resultsEl.children.at(Position.FIRST).textContent,
      Strings.itinerary.emptyText.regions
   );
});


test('Test_RenderRegionSelectionView_TestRegionAndExhibits_ExpectChoiceRows', () => {
   const resultsEl = createDomNode('div', 'itin-results');
   const regionName = 'Africa';
   const savanna = AFRICA_SAVANNA;
   const rainforest = INDOOR_RAINFOREST;

   RegionSelectorRenderer.renderRegionSelectionView(
      resultsEl,
      [{ name: regionName, exhibits: [savanna, rainforest] }],
      new Set([savanna])
   );

   const buttons = resultsEl.querySelectorAll('.itin-region-choice-row');
   assert.equal(buttons.length, 3);
   assert.equal(buttons[Position.FIRST].dataset.action, 'toggle-region');
   assert.equal(buttons[Position.FIRST].dataset.region, regionName);
   assert.equal(buttons[Position.SECOND].dataset.action, 'toggle-exhibit');
   assert.equal(buttons[Position.SECOND].dataset.exhibit, savanna);
});


test('Test_BindRegionSelectionEvents_TestToggles_ExpectRouted', () => {
   const resultsEl = createDomNode('div', 'itin-results');
   const regionCalls = [];
   const exhibitCalls = [];
   const regionName = 'Africa';
   const exhibitName = AFRICA_SAVANNA;

   RegionSelectorRenderer.bindRegionSelectionEvents(resultsEl, {
      onToggleRegion: (name) => {
         regionCalls.push(name);
      },
      onToggleExhibit: (name, exhibit) => {
         exhibitCalls.push({ regionName: name, exhibitName: exhibit });
      },
   });
   RegionSelectorRenderer.renderRegionSelectionView(
      resultsEl,
      [{ name: regionName, exhibits: [exhibitName] }],
      new Set()
   );
   const [regionButton, exhibitButton] = resultsEl.querySelectorAll('.itin-region-choice-row');

   dispatchResultsClick(resultsEl, regionButton);
   dispatchResultsClick(resultsEl, exhibitButton);

   assert.deepEqual(regionCalls, [regionName]);
   assert.deepEqual(exhibitCalls, [{ regionName, exhibitName }]);
});


test('Test_BindRegionSelectionEvents_TestMissingResultsEl_ExpectNoOp', () => {
   RegionSelectorRenderer.bindRegionSelectionEvents(null, {
      onToggleRegion: () => {
         assert.fail('should not register listeners');
      },
   });
});


test('Test_BindRegionSelectionEvents_TestNonButtonClick_ExpectIgnored', () => {
   const resultsEl = createDomNode('div', 'itin-results');
   const regionCalls = [];
   const labelText = 'Africa';

   RegionSelectorRenderer.bindRegionSelectionEvents(resultsEl, {
      onToggleRegion: (regionName) => {
         regionCalls.push(regionName);
      },
   });
   const label = createDomNode('div', 'itin-panel-name', labelText);
   resultsEl.appendChild(label);

   dispatchResultsClick(resultsEl, label);

   assert.deepEqual(regionCalls, []);
});


test('Test_RenderRegionSelectionView_TestRerenderFocusedRegion_ExpectEquivalentRowFocused', () => {
   _enableActiveElementFocus();
   const resultsEl = createDomNode('div', 'itin-results');
   const first = _renderAfrica(resultsEl);
   const regionButton = first.rows[Position.FIRST];

   regionButton.focus();
   _renderAfrica(resultsEl, new Set([first.savanna, first.rainforest]));
   const focused = document.activeElement;

   assert.equal(focused.dataset.action, 'toggle-region');
   assert.equal(focused.dataset.region, first.regionName);
   assert.notEqual(focused, regionButton);
   assert.equal(resultsEl.contains(focused), true);
});


test('Test_RenderRegionSelectionView_TestRerenderFocusedExhibit_ExpectEquivalentRowFocused', () => {
   _enableActiveElementFocus();
   const resultsEl = createDomNode('div', 'itin-results');
   const first = _renderAfrica(resultsEl);
   const exhibitButton = first.rows[Position.SECOND];

   exhibitButton.focus();
   _renderAfrica(resultsEl, new Set([first.savanna]));
   const focused = document.activeElement;

   assert.equal(focused.dataset.action, 'toggle-exhibit');
   assert.equal(focused.dataset.exhibit, first.savanna);
   assert.notEqual(focused, exhibitButton);
});


test('Test_RenderRegionSelectionView_TestFocusOutsideList_ExpectFocusUnchanged', () => {
   _enableActiveElementFocus();
   const resultsEl = createDomNode('div', 'itin-results');
   const nextButton = createDomNode('button', 'itin-next');
   nextButton.focus = () => {
      document.activeElement = nextButton;
   };
   nextButton.focus();
   _renderAfrica(resultsEl);
   _renderAfrica(resultsEl, new Set());

   assert.equal(document.activeElement, nextButton);
});


test('Test_RenderRegionSelectionView_TestFocusedRowRemoved_ExpectNoRowFocused', () => {
   _enableActiveElementFocus();
   const resultsEl = createDomNode('div', 'itin-results');
   const first = _renderAfrica(resultsEl);
   first.rows[Position.FIRST].focus();

   RegionSelectorRenderer.renderRegionSelectionView(
      resultsEl,
      [{ name: 'Americas', exhibits: [TestPlaces.exhibits.AMERICAS_PAVILION] }],
      new Set()
   );

   assert.equal(document.activeElement, first.rows[Position.FIRST]);
   assert.equal(resultsEl.contains(document.activeElement), false);
});


test('Test_GetFocusedChoiceRow_TestFocusOnNonRowChild_ExpectNull', () => {
   _enableActiveElementFocus();
   const resultsEl = createDomNode('div', 'itin-results');
   const empty = RegionSelectorRendererHelper.createEmptyState('empty');
   resultsEl.appendChild(empty);
   empty.focus();

   assert.equal(RegionSelectorRendererHelper.getFocusedChoiceRow(resultsEl), null);
});


test('Test_IsSameChoiceRow_TestDifferentActionOrRegion_ExpectFalse', () => {
   const regionRow = createDomNode('button', 'itin-region-choice-row');
   const exhibitRow = createDomNode('button', 'itin-region-choice-row');
   const otherRegion = createDomNode('button', 'itin-region-choice-row');
   const otherExhibit = createDomNode('button', 'itin-region-choice-row');
   regionRow.dataset.action = 'toggle-region';
   regionRow.dataset.region = 'Africa';
   exhibitRow.dataset.action = 'toggle-exhibit';
   exhibitRow.dataset.region = 'Africa';
   exhibitRow.dataset.exhibit = AFRICA_SAVANNA;
   otherRegion.dataset.action = 'toggle-region';
   otherRegion.dataset.region = 'Americas';
   otherExhibit.dataset.action = 'toggle-exhibit';
   otherExhibit.dataset.region = 'Africa';
   otherExhibit.dataset.exhibit = INDOOR_RAINFOREST;

   assert.equal(RegionSelectorRendererHelper.isSameChoiceRow(regionRow, regionRow), true);
   assert.equal(RegionSelectorRendererHelper.isSameChoiceRow(regionRow, exhibitRow), false);
   assert.equal(RegionSelectorRendererHelper.isSameChoiceRow(regionRow, otherRegion), false);
   assert.equal(RegionSelectorRendererHelper.isSameChoiceRow(exhibitRow, otherExhibit), false);
});
