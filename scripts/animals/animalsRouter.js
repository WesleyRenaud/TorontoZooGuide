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

   static focusListItem(listEl, label) {
      if (label && listEl.children) {
         for (const buttonEl of listEl.children) {
            if (buttonEl.textContent.trim() === label) {
               buttonEl.focus();
               return;
            }
         }
      }

      if (!listEl.firstElementChild) {
         return;
      }

      listEl.firstElementChild.focus();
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

      async function runNavigation(task, render, { focus = true, focusLabel = null } = {}) {
         const navigationId = beginNavigation();
         const result = await task();

         if (!isLatestNavigation(navigationId)) {
            return;
         }

         render(result);
         if (focus) {
            AnimalsRouter.focusListItem(listEl, focusLabel);
         }
      }

      function shouldShowExhibits(region) {
         return region?.hasExhibits === true;
      }

      function createAnimalsBackHandler(regionName, exhibitName) {
         if (regionName === exhibitName) {
            return () => showRegions({ focusLabel: regionName });
         }

         return () => showExhibits(regionName, { focusLabel: exhibitName });
      }

      function showRegionSelection(region) {
         if (shouldShowExhibits(region)) {
            return showExhibits(region.name);
         }

         return showAnimals(region.name, region.name);
      }

      async function showRegions({ focus = true, focusLabel = null } = {}) {
         await runNavigation(() => AnimalsClient.getRegions(), (regions) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionsHeadingText);
            listView.renderRegions(regions, {
               onRegionSelected: showRegionSelection,
            });
         }, { focus, focusLabel });
      }

      async function showExhibits(regionName, { focusLabel = null } = {}) {
         await runNavigation(() => AnimalsClient.getExhibitsInRegion(regionName), (exhibits) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            listView.renderExhibits(exhibits, {
               onBack: () => showRegions({ focusLabel: regionName }),
               onExhibitSelected: exhibitName => showAnimals(regionName, exhibitName),
            });
         }, { focusLabel });
      }

      async function showAnimals(regionName, exhibitName, { focusLabel = null } = {}) {
         await runNavigation(() => AnimalsClient.getAnimalsInExhibit(exhibitName), (animals) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            listView.renderAnimals(exhibitName, animals, {
               onBack: createAnimalsBackHandler(regionName, exhibitName),
               onAnimalSelected: animalName => showAnimalDetail(regionName, exhibitName, animalName),
            });
         }, { focusLabel });
      }

      async function showAnimalDetail(regionName, exhibitName, animalName) {
         await runNavigation(
            () => AnimalsClient.getAnimalInformation({ species: animalName, exhibit: exhibitName }),
            (animalInfo) => {
            AnimalsRouter.setHeadingText(pageHeadingEl, regionName);
            detailView.render(animalInfo, {
               regionName,
               exhibitName,
               onBack: () => showAnimals(regionName, exhibitName, { focusLabel: animalName }),
            });
         });
      }

      function start() {
         return showRegions({ focus: false });
      }

      return { start };
   }
}
