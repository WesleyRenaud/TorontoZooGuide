import assert from 'node:assert/strict';
import test from 'node:test';

import { AnimalDetailView } from '../../../scripts/animals/animalDetailView.js';
import { AnimalsClient } from '../../../scripts/api/animalsClient.js';
import { AnimalsRouter } from '../../../scripts/animals/animalsRouter.js';
import { ListView } from '../../../scripts/animals/listView.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';


async function _flush() {
   await Promise.resolve();
   await Promise.resolve();
}


function _installRouterStubs({
   renders,
   getListHandlers,
   setListHandlers,
   setDetailHandlers,
}) {
   const originals = {
      createAnimalsListView: ListView.createAnimalsListView,
      createAnimalDetailView: AnimalDetailView.createAnimalDetailView,
      getRegions: AnimalsClient.getRegions,
      getExhibitsInRegion: AnimalsClient.getExhibitsInRegion,
      getAnimalsInExhibit: AnimalsClient.getAnimalsInExhibit,
      getAnimalInformation: AnimalsClient.getAnimalInformation,
   };

   ListView.createAnimalsListView = () => ({
      renderRegions(regions, handlers) {
         renders.regions.push(regions);
         setListHandlers(handlers);
      },
      renderExhibits(exhibits, handlers) {
         renders.exhibits.push({ exhibits });
         setListHandlers(handlers);
      },
      renderAnimals(exhibitName, animals, handlers) {
         renders.animals.push({ exhibitName, animals });
         setListHandlers(handlers);
      },
   });
   AnimalDetailView.createAnimalDetailView = () => ({
      render(animalInfo, handlers) {
         renders.detail.push({ animalInfo, handlers });
         setDetailHandlers(handlers);
      },
   });
   AnimalsClient.getRegions = async () => [
      { name: 'Africa', hasExhibits: true },
      { name: 'Australasia', hasExhibits: false },
   ];
   AnimalsClient.getExhibitsInRegion = async (regionName) => [`${regionName}-exhibit`];
   AnimalsClient.getAnimalsInExhibit = async (exhibitName) => [`${exhibitName}-animal`];
   AnimalsClient.getAnimalInformation = async ({ species, exhibit }) => ({
      species,
      exhibit,
   });

   return originals;
}


function _restoreRouterStubs(originals) {
   ListView.createAnimalsListView = originals.createAnimalsListView;
   AnimalDetailView.createAnimalDetailView = originals.createAnimalDetailView;
   AnimalsClient.getRegions = originals.getRegions;
   AnimalsClient.getExhibitsInRegion = originals.getExhibitsInRegion;
   AnimalsClient.getAnimalsInExhibit = originals.getAnimalsInExhibit;
   AnimalsClient.getAnimalInformation = originals.getAnimalInformation;
}


function _createListWithHeading(headingText) {
   const headingEl = {
      textContent: headingText,
      classList: {
         contains: (className) => className === 'sr-only',
      },
   };

   return {
      headingEl,
      listEl: { previousElementSibling: headingEl },
   };
}


function _createFocusableList(labels, focused) {
   const children = labels.map((label) => ({
      textContent: label,
      focus() {
         focused.push(label);
      },
   }));

   return {
      children,
      firstElementChild: children.at(Position.FIRST),
      previousElementSibling: null,
   };
}


test('Test_FocusListItem_TestMatchingLabel_ExpectItemFocused', () => {
   const focused = [];
   const listEl = _createFocusableList(['Back', 'Africa', 'Americas'], focused);

   AnimalsRouter.focusListItem(listEl, 'Americas');

   assert.deepEqual(focused, ['Americas']);
});


test('Test_FocusListItem_TestNoLabel_ExpectFirstItemFocused', () => {
   const focused = [];
   const listEl = _createFocusableList(['Back', 'Africa'], focused);

   AnimalsRouter.focusListItem(listEl, null);

   assert.deepEqual(focused, ['Back']);
});


test('Test_FocusListItem_TestUnknownLabel_ExpectFirstItemFocused', () => {
   const focused = [];
   const listEl = _createFocusableList(['Back', 'Africa'], focused);

   AnimalsRouter.focusListItem(listEl, 'missing-item');

   assert.deepEqual(focused, ['Back']);
});


test('Test_FocusListItem_TestEmptyList_ExpectNoFocus', () => {
   const listEl = { firstElementChild: null };

   assert.doesNotThrow(() => AnimalsRouter.focusListItem(listEl, null));
});


test('Test_CreateAnimalsRouter_TestBackAtEachLevel_ExpectDrilledItemFocused', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   let detailHandlers;
   const focused = [];
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const species = `${exhibitName}-animal`;
   const listEl = _createFocusableList(['Back', region.name, exhibitName, species], focused);
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: (handlers) => { detailHandlers = handlers; },
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();
   listHandlers.onExhibitSelected(exhibitName);
   await _flush();
   listHandlers.onAnimalSelected(species);
   await _flush();
   focused.length = 0;

   detailHandlers.onBack();
   await _flush();
   listHandlers.onBack();
   await _flush();
   listHandlers.onBack();
   await _flush();

   assert.deepEqual(focused, [species, exhibitName, region.name]);
});


test('Test_CreateAnimalsRouter_TestBackFromRegionWithoutExhibits_ExpectRegionFocused', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const focused = [];
   const region = { name: 'Australasia', hasExhibits: false };
   const listEl = _createFocusableList(['Africa', region.name], focused);
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();
   focused.length = 0;

   listHandlers.onBack();
   await _flush();

   assert.deepEqual(focused, [region.name]);
});


test('Test_CreateAnimalsRouter_TestDrillDownAndBack_ExpectHeadingNamesSelectedRegion', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   let detailHandlers;
   const regionsHeadingText = 'regions-heading';
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const { headingEl, listEl } = _createListWithHeading(regionsHeadingText);
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: (handlers) => { detailHandlers = handlers; },
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl });
   await router.start();
   await _flush();

   assert.equal(headingEl.textContent, regionsHeadingText);

   listHandlers.onRegionSelected(region);
   await _flush();

   assert.equal(headingEl.textContent, region.name);

   listHandlers.onExhibitSelected(exhibitName);
   await _flush();

   assert.equal(headingEl.textContent, region.name);

   listHandlers.onAnimalSelected('Lion');
   await _flush();

   assert.equal(headingEl.textContent, region.name);

   detailHandlers.onBack();
   await _flush();
   listHandlers.onBack();
   await _flush();

   assert.equal(headingEl.textContent, region.name);

   listHandlers.onBack();
   await _flush();

   assert.equal(headingEl.textContent, regionsHeadingText);
});


test('Test_CreateAnimalsRouter_TestRegionWithoutExhibits_ExpectHeadingNamesSelectedRegion', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const regionsHeadingText = 'regions-heading';
   const region = { name: 'Australasia', hasExhibits: false };
   const { headingEl, listEl } = _createListWithHeading(regionsHeadingText);
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl });
   await router.start();
   await _flush();

   listHandlers.onRegionSelected(region);
   await _flush();

   assert.equal(headingEl.textContent, region.name);

   listHandlers.onBack();
   await _flush();

   assert.equal(headingEl.textContent, regionsHeadingText);
});


test('Test_FindPageHeading_TestPreviousSiblingNotScreenReaderOnly_ExpectNull', () => {
   const listEl = {
      previousElementSibling: {
         classList: {
            contains: () => false,
         },
      },
   };

   assert.equal(AnimalsRouter.findPageHeading(listEl), null);
});


test('Test_CreateAnimalsRouter_TestStart_ExpectRegions', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   let detailHandlers;
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: (handlers) => { detailHandlers = handlers; },
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });

   await router.start();
   await _flush();

   assert.equal(renders.regions.length, Position.SECOND);
   assert.ok(listHandlers);
   assert.equal(detailHandlers, undefined);
});


test('Test_CreateAnimalsRouter_TestRegionSelected_ExpectExhibits', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();

   listHandlers.onRegionSelected(region);
   await _flush();

   assert.deepEqual(renders.exhibits.at(Position.FIRST).exhibits, [`${region.name}-exhibit`]);
});


test('Test_CreateAnimalsRouter_TestExhibitSelected_ExpectAnimals', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();

   listHandlers.onExhibitSelected(exhibitName);
   await _flush();

   assert.equal(renders.animals.at(Position.FIRST).exhibitName, exhibitName);
});


test('Test_CreateAnimalsRouter_TestAnimalSelected_ExpectDetail', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const species = 'Lion';
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();
   listHandlers.onExhibitSelected(exhibitName);
   await _flush();

   listHandlers.onAnimalSelected(species);
   await _flush();

   assert.equal(renders.detail.at(Position.FIRST).animalInfo.species, species);
});


test('Test_CreateAnimalsRouter_TestBackFromDetail_ExpectAnimalsRerendered', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   let detailHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: (handlers) => { detailHandlers = handlers; },
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();
   listHandlers.onExhibitSelected(exhibitName);
   await _flush();
   listHandlers.onAnimalSelected('Lion');
   await _flush();

   detailHandlers.onBack();
   await _flush();

   assert.equal(renders.animals.length, 2);
});


test('Test_CreateAnimalsRouter_TestBackFromAnimals_ExpectExhibitsRerendered', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const exhibitName = `${region.name}-exhibit`;
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();
   listHandlers.onExhibitSelected(exhibitName);
   await _flush();

   listHandlers.onBack();
   await _flush();

   assert.equal(renders.exhibits.length, 2);
});


test('Test_CreateAnimalsRouter_TestBackFromExhibits_ExpectRegionsRerendered', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Africa', hasExhibits: true };
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();

   listHandlers.onBack();
   await _flush();

   assert.equal(renders.regions.length, 2);
});


test('Test_CreateAnimalsRouter_TestRegionWithoutExhibits_ExpectAnimals', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Australasia', hasExhibits: false };
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();

   listHandlers.onRegionSelected(region);
   await _flush();
   const lastAnimals = renders.animals.at(Position.LAST);

   assert.equal(lastAnimals.exhibitName, region.name);
});


test('Test_CreateAnimalsRouter_TestBackFromRegionWithoutExhibits_ExpectRegions', async () => {
   const renders = { regions: [], exhibits: [], animals: [], detail: [] };
   let listHandlers;
   const region = { name: 'Australasia', hasExhibits: false };
   const originals = _installRouterStubs({
      renders,
      setListHandlers: (handlers) => { listHandlers = handlers; },
      setDetailHandlers: () => {},
   });

   using cleanup = deferCleanup(() => {
      _restoreRouterStubs(originals);
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: { id: 'list' } });
   await router.start();
   await _flush();
   listHandlers.onRegionSelected(region);
   await _flush();

   listHandlers.onBack();
   await _flush();

   assert.equal(renders.regions.length, 2);
});


test('Test_CreateAnimalsRouter_TestStaleNavigation_ExpectSkippedRender', async () => {
   const originals = {
      createAnimalsListView: ListView.createAnimalsListView,
      createAnimalDetailView: AnimalDetailView.createAnimalDetailView,
      getRegions: AnimalsClient.getRegions,
   };
   let resolveFirst;
   const renders = [];
   const firstRegions = [{ name: 'First' }];
   const secondRegions = [{ name: 'Second' }];

   ListView.createAnimalsListView = () => ({
      renderRegions(regions) {
         renders.push(regions);
      },
      renderExhibits() {},
      renderAnimals() {},
   });
   AnimalDetailView.createAnimalDetailView = () => ({ render() {} });
   AnimalsClient.getRegions = () => new Promise((resolve) => {
      resolveFirst = resolve;
   });

   using cleanup = deferCleanup(() => {
      ListView.createAnimalsListView = originals.createAnimalsListView;
      AnimalDetailView.createAnimalDetailView = originals.createAnimalDetailView;
      AnimalsClient.getRegions = originals.getRegions;
   });

   const router = AnimalsRouter.createAnimalsRouter({ listEl: {} });
   const first = router.start();
   AnimalsClient.getRegions = async () => secondRegions;
   await router.start();
   resolveFirst(firstRegions);
   await first;

   assert.deepEqual(renders, [secondRegions]);
});
