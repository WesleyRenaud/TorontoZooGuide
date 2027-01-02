import { GuardiansTalkLinkedAnimalOpener } from '../guardians/guardiansTalkLinkedAnimalOpener.js';
import { ScheduleItemView } from '../itinerary/panel/components/scheduleItemView.js';
import { AnimalSelectorModel } from '../itinerary/selectors/animalSelector/animalSelectorModel.js';
import { AttractionSelectorModel } from '../itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { ResultRenderer } from '../itinerary/selectors/base/resultRenderer.js';
import { GuardiansTalkSelectorModel } from '../itinerary/selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { WildEncounterSelectorModel } from '../itinerary/selectors/wildEncounterSelector/wildEncounterSelectorModel.js';
import { SpeciesFragment } from '../overlays/speciesFragment.js';
import { SearchResultPresenter } from './searchResultPresenter.js';
import { ItemType } from '../shared/enums/itemType.js';
import { ItemButtonName } from '../shared/itemButtonName.js';
import { Strings } from '../strings.js';

export class SearchResultRowBuilder {
   static getRowLeftRenderers() {
      if (SearchResultRowBuilder._rowLeftRenderers) {
         return SearchResultRowBuilder._rowLeftRenderers;
      }

      SearchResultRowBuilder._rowLeftRenderers = {
         [ItemType.ANIMAL]: ResultRenderer.createDefaultSelectorRowLeftRenderer({
            getTitle: AnimalSelectorModel.getAnimalTitleLine,
            getTitleParts: (row) => ({
               species: AnimalSelectorModel.getAnimalSpecies(row),
               enclosureName: AnimalSelectorModel.getAnimalEnclosureName(row),
            }),
            getSubtitle: AnimalSelectorModel.getAnimalSubtitle,
            getImageSrc: AnimalSelectorModel.buildAnimalImageSrc,
            getInfoLink: () => null,
            onTitleClick: SpeciesFragment.openAnimalSpeciesOverlay,
         }),
         [ItemType.ATTRACTION]: ResultRenderer.createDefaultSelectorRowLeftRenderer({
            getTitle: AttractionSelectorModel.getAttractionTitle,
            getSubtitle: AttractionSelectorModel.getAttractionSubtitle,
            getImageSrc: AttractionSelectorModel.buildAttractionImageSrc,
            getInfoLink: () => null,
            getTitleHref: AttractionSelectorModel.getAttractionInfoLink,
         }),
         [ItemType.WILD_ENCOUNTER]: SearchResultPresenter.createSearchImageRowRenderer({
            presentation: SearchResultPresenter.SEARCH_RESULT_PRESENTATIONS.wildEncounter,
            imageDirectory: 'wild-encounters',
            getInfoLink: () => null,
            getTitleHref: WildEncounterSelectorModel.getWildEncounterLink,
         }),
         [ItemType.GUARDIANS_TALK]: ResultRenderer.createDefaultSelectorRowLeftRenderer({
            getTitle: GuardiansTalkSelectorModel.getGuardiansTalkDisplayName,
            getTitleSuffix: GuardiansTalkSelectorModel.getGuardiansTalkTitleSuffix,
            getSubtitle: GuardiansTalkSelectorModel.getGuardiansTalkSubtitle,
            getImageSrc: GuardiansTalkSelectorModel.buildGuardiansTalkImageSrc,
            getInfoLink: () => null,
            onTitleClick: GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal,
            shouldEnableTitleClick: (row) => Boolean(GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal(row)),
         }),
         ...SearchResultPresenter.createSearchImageRowRenderers([
            {
               type: ItemType.RESTAURANT,
               imageDirectory: 'restaurants',
               getInfoLink: SearchResultPresenter.getRestaurantMenuLink,
            },
            { type: ItemType.GIFT_SHOP, imageDirectory: 'gift-shops' },
            { type: ItemType.PAVILION, imageDirectory: 'pavilions' },
            {
               type: ItemType.TRANSPORTATION_STATION,
               imageDirectory: 'transportation-stations',
            },
         ]),
      };

      return SearchResultRowBuilder._rowLeftRenderers;
   }

   static getRowTitle(row) {
      const presentation = SearchResultPresenter.getSearchResultPresentation(row);
      const title = presentation.getTitle(row) || '';
      const suffix = typeof presentation.getTitleSuffix === 'function'
         ? presentation.getTitleSuffix(row)
         : '';

      return `${title}${suffix}`;
   }

   static getRowSubtitle(row) {
      return SearchResultPresenter.getSearchResultPresentation(row).getSubtitle(row);
   }

   static createTextElement(className, text) {
      const element = document.createElement('div');
      element.className = className;
      element.textContent = text;

      return element;
   }

   static createResultText(row) {
      const left = document.createElement('div');
      left.className = 'animal-result-left';

      left.appendChild(
         SearchResultRowBuilder.createTextElement('animal-result-species', SearchResultRowBuilder.getRowTitle(row))
      );

      const subtitle = SearchResultRowBuilder.getRowSubtitle(row);

      if (subtitle) {
         left.appendChild(
            SearchResultRowBuilder.createTextElement('animal-result-exhibit', subtitle)
         );
      }

      return left;
   }

   static createResultContent(row) {
      const renderWithImage = SearchResultRowBuilder.getRowLeftRenderers()[row.type];

      if (renderWithImage) {
         return renderWithImage(row);
      }

      return SearchResultRowBuilder.createResultText(row);
   }

   static createFocusButton(row, onFocusRow) {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'animal-result-map-btn';
      button.textContent = Strings.common.viewOnMap;
      const title = SearchResultRowBuilder.getRowTitle(row);
      button.setAttribute(
         'aria-label',
         ItemButtonName.fromLabel(Strings.common.viewOnMap, title)
      );

      button.addEventListener('click', async (event) => {
         event.stopPropagation();

         const pending = onFocusRow?.(row);

         if (pending) {
            button.setAttribute(
               'aria-label',
               ItemButtonName.fromLabel(Strings.common.loading, title)
            );

            try {
               await ScheduleItemView.runScheduleItemButtonAction(button, () => pending, Strings.common.loading);
            }
            finally {
               button.setAttribute(
                  'aria-label',
                  ItemButtonName.fromLabel(Strings.common.viewOnMap, title)
               );
            }
         }
      });

      return button;
   }

   static createSearchResultItem(row, onFocusRow) {
      const item = document.createElement('div');
      item.className = 'animal-result';

      item.append(
         SearchResultRowBuilder.createResultContent(row),
         SearchResultRowBuilder.createFocusButton(row, onFocusRow)
      );

      return item;
   }

   static createSearchResultsFragment(rows, onFocusRow) {
      const fragment = document.createDocumentFragment();

      rows.forEach((row) => {
         fragment.appendChild(SearchResultRowBuilder.createSearchResultItem(row, onFocusRow));
      });

      return fragment;
   }
}
