import { AnimalDetailView } from './animalDetailView.js';
import { AnimalsClient } from '../api/animalsClient.js';
import { ListView } from './listView.js';

export class AnimalsRouter {
   static findPageHeading(listEl) {
      const headingEl = listEl.previousElementSibling;

      if (!headingEl) {
         return null;
      }

      if (!headingEl.classList.contains('sr-only')) {
         return null;
      }

      return headingEl;
   }

   static setHeadingText(headingEl, text) {
      if (!headingEl) {
         return;
      }

      headingEl.textContent = text;
   }

   static createAnimalsRouter({ listEl }) {
      const listView = ListView.createAnimalsListView({ listEl });
      const detailView = AnimalDetailView.createAnimalDetailView({ listEl });
      let latestNavigationId = 0;
      const pageHeadingEl = AnimalsRouter.findPageHeading(listEl);
      let regionsHeadingText = null;

      if (pageHeadingEl) {
         regionsHeadingText = pageHeadingEl.textContent;
      }

      function beginNavigation() {
         latestNavigationId += 1;
         return latestNavigationId;
      }

      function isLatestNavigation(navigationId) {
         return navigationId === latestNavigationId;
      }

      async function runNavigation(task, render, { focus = true } = {}) {
         const navigationId = beginNavigation();
         const result = await task();

         if (!isLatestNavigation(navigationId)) {
            return;
         }

         render(result);
         if (focus) {
            listEl.firstElementChild?.focus();
         }
      }

      function shouldShowExhibits(region) {
         return region?.hasExhibits === true;
      }

      function createAnimalsBackHandler(regionName, exhibitName) {
         if (regionName === exhibitName) {
            return showRegions;
         }

         return () => showExhibits(regionName);
      }

      function showRegionSelection(region) {
         if (shouldShowExhibits(region)) {
            return showExhibits(region.name);
         }

         return showAnimals(region.name, region.name);
      }

      async function showRegions({ focus = true } = {}) {
         await runNavigation(() => AnimalsClient.getRegions(), (regions) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionsHeadingText);
            listView.renderRegions(regions, {
               onRegionSelected: showRegionSelection,
            });
         }, { focus });
      }

      async function showExhibits(regionName) {
         await runNavigation(() => AnimalsClient.getExhibitsInRegion(regionName), (exhibits) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            listView.renderExhibits(exhibits, {
               onBack: showRegions,
               onExhibitSelected: exhibitName => showAnimals(regionName, exhibitName),
            });
         });
      }

      async function showAnimals(regionName, exhibitName) {
         await runNavigation(() => AnimalsClient.getAnimalsInExhibit(exhibitName), (animals) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            listView.renderAnimals(exhibitName, animals, {
               onBack: createAnimalsBackHandler(regionName, exhibitName),
               onAnimalSelected: animalName => showAnimalDetail(regionName, exhibitName, animalName),
            });
         });
      }

      async function showAnimalDetail(regionName, exhibitName, animalName) {
         await runNavigation(
            () => AnimalsClient.getAnimalInformation({ species: animalName, exhibit: exhibitName }),
            (animalInfo) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            detailView.render(animalInfo, {
               regionName,
               exhibitName,
               onBack: () => showAnimals(regionName, exhibitName),
            });
         });
      }

      function start() {
         return showRegions({ focus: false });
      }

      return { start };
   }
}
