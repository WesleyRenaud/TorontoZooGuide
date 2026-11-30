import { ItemRowDescriptionHelper } from './components/itemRowDescriptionHelper.js';
import { GuardiansTalkLinkedAnimalOpener } from '../../guardians/guardiansTalkLinkedAnimalOpener.js';
import { ItineraryItemFormatter } from './itineraryItemFormatter.js';
import { ItineraryTransportationAnimal } from '../itineraryTransportationAnimal.js';
import { SpeciesFragment } from '../../overlays/speciesFragment.js';
import { RowActionPresenter } from './rowActionPresenter.js';
import { RowAlertPresenter } from './rowAlertPresenter.js';
import { RowBuilder } from './rowBuilder.js';
import { RowPresenter } from './rowPresenter.js';
import { ScheduledOccurrenceSorter } from '../scheduledOccurrenceSorter.js';
import { AnimalSelectorModel } from '../selectors/animalSelector/animalSelectorModel.js';
import { GuardiansTalkSelectorModel } from '../selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { TransportationSelectorModel } from '../selectors/transportationSelector/transportationSelectorModel.js';
import { WildEncounterSelectorModel } from '../selectors/wildEncounterSelector/wildEncounterSelectorModel.js';
import { ScheduleItemKind } from '../../shared/enums/scheduleItemKind.js';
import { Strings } from '../../strings.js';

export class ItineraryPanelRowsBuilder {
   static buildRowDescriptionProps(itemType, item, rowIdScope) {
      return {
         rowIdScope,
         rowItemType: itemType,
         rowItemKey: ItemRowDescriptionHelper.readItemKey(itemType, item),
      };
   }

   static buildAnimalMetaLines(animal, includeApproximateStartTime) {
      const metaLines = [AnimalSelectorModel.getAnimalSubtitle(animal)];

      if (includeApproximateStartTime) {
         metaLines.push(RowPresenter.buildApproximateStartTimeFieldLine(animal));
      }

      return metaLines;
   }

   static buildAnimalRows(
      animals = [],
      {
         onUnscheduleItem = null,
         onScheduleItem = null,
         onRemoveItem = null,
         includeApproximateStartTime,
         rowIdScope,
      } = {}
   ) {
      return RowBuilder.buildRows(
         animals.filter((item) => !ItineraryTransportationAnimal.isAddedByTransportation(item)),
         {
         normalizeItem: ItineraryItemFormatter.normalizeAnimal,
         prepareItems: (normalizedItems) => ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime(
            RowBuilder.buildUniqueAnimals(normalizedItems)
         ),
         buildRowProps: (animal) => {
            const alert = RowAlertPresenter.buildAnimalAlert(animal);

            return {
               species: AnimalSelectorModel.getAnimalSpecies(animal),
               enclosureName: AnimalSelectorModel.getAnimalEnclosureName(animal),
               imageSrc: RowPresenter.buildImageSrc(
                  ScheduleItemKind.ANIMAL.itemType,
                  animal.exhibit,
                  AnimalSelectorModel.getAnimalSpecies(animal)
               ),
               metaLines: RowPresenter.buildMetaLines(
                  ItineraryPanelRowsBuilder.buildAnimalMetaLines(
                     animal,
                     includeApproximateStartTime
                  )
               ),
               alertLine: alert.line,
               alertTone: alert.tone,
               onNameClick: () => SpeciesFragment.openAnimalSpeciesOverlay(animal),
               nameButtonLabelTemplate: Strings.itinerary.panel.nameButtonSpeciesInfo,
               ...ItineraryPanelRowsBuilder.buildRowDescriptionProps(
                  ScheduleItemKind.ANIMAL.itemType,
                  animal,
                  rowIdScope
               ),
               ...RowPresenter.buildLinkRowProps(animal.link),
               ...RowActionPresenter.buildRowScheduleActionProps(
                  ScheduleItemKind.ANIMAL.itemType,
                  animal,
                  { onUnscheduleItem, onScheduleItem, onRemoveItem }
               ),
            };
         },
      });
   }

   static buildAttractionRows(
      attractions = [],
      {
         onUnscheduleItem = null,
         onScheduleItem = null,
         onRemoveItem = null,
         rowIdScope,
      } = {}
   ) {
      return RowBuilder.buildNamedRows(attractions, {
         normalizeItem: ItineraryItemFormatter.normalizeAttraction,
         prepareItems: ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime,
         defaultName: Strings.entityLabels.attraction,
         imageDirectory: ScheduleItemKind.ATTRACTION.itemType,
         getName: (attraction) => attraction.name,
         getMetaLines: (attraction) => [
            attraction.subtitle,
            RowPresenter.buildFieldLine(Strings.labels.location, attraction.region),
            RowPresenter.buildFieldLine(Strings.labels.price, attraction.price),
            RowPresenter.buildApproximateStartTimeFieldLine(attraction),
         ],
         getAlertLine: RowAlertPresenter.buildAttractionRemovalReasonLine,
         extendRowProps: (attraction) => ({
            ...RowPresenter.buildTitleLinkRowProps(attraction.infoLink),
            ...ItineraryPanelRowsBuilder.buildRowDescriptionProps(
               ScheduleItemKind.ATTRACTION.itemType,
               attraction,
               rowIdScope
            ),
            ...RowActionPresenter.buildRowScheduleActionProps(
               ScheduleItemKind.ATTRACTION.itemType,
               attraction,
               { onUnscheduleItem, onScheduleItem, onRemoveItem }
            ),
         }),
      });
   }

   static buildTransportationRows(
      transportations = [],
      {
         onUnscheduleItem = null,
         onScheduleItem = null,
         onRemoveItem = null,
         rowIdScope,
      } = {}
   ) {
      return RowBuilder.buildNamedRows(transportations, {
         normalizeItem: ItineraryItemFormatter.normalizeTransportation,
         prepareItems: ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime,
         defaultName: Strings.entityLabels.transportation,
         imageDirectory: ScheduleItemKind.TRANSPORTATION.itemType,
         getName: TransportationSelectorModel.getTransportationName,
         getMetaLines: (transportation) => [
            TransportationSelectorModel.buildTransportationStationsLine(transportation),
            RowPresenter.buildApproximateStartTimeFieldLine(transportation),
         ],
         getAlertLine: RowAlertPresenter.buildAttractionRemovalReasonLine,
         extendRowProps: (transportation) => ({
            ...RowPresenter.buildTitleLinkRowProps(transportation.infoLink),
            ...ItineraryPanelRowsBuilder.buildRowDescriptionProps(
               ScheduleItemKind.TRANSPORTATION.itemType,
               transportation,
               rowIdScope
            ),
            ...RowActionPresenter.buildRowScheduleActionProps(
               ScheduleItemKind.TRANSPORTATION.itemType,
               transportation,
               { onUnscheduleItem, onScheduleItem, onRemoveItem }
            ),
         }),
      });
   }

   static buildGuardiansRows(
      guardiansTalks = [],
      { onRemoveItem = null, rowIdScope } = {}
   ) {
      return RowBuilder.buildRows(guardiansTalks, {
         normalizeItem: ItineraryItemFormatter.normalizeTalk,
         prepareItems: ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime,
         buildRowProps: (talk) => ({
            name: GuardiansTalkSelectorModel.getGuardiansTalkDisplayName(talk)
               || Strings.entityLabels.guardiansTalk,
            nameSuffix: GuardiansTalkSelectorModel.getGuardiansTalkTitleSuffix(talk),
            imageSrc: RowPresenter.buildImageSrc(
               'guardians-talks',
               talk.location,
               GuardiansTalkSelectorModel.getGuardiansTalkName(talk)
            ),
            metaLines: RowPresenter.buildMetaLines([
               RowPresenter.buildFieldLine(Strings.labels.location, talk.location),
               RowPresenter.buildScheduledTimeFieldLine(talk),
            ]),
            alertLine: RowAlertPresenter.buildGuardiansRemovalReasonLine(talk),
            ...ItineraryPanelRowsBuilder.buildRowDescriptionProps(
               ScheduleItemKind.GUARDIANS_TALK.itemType,
               talk,
               rowIdScope
            ),
            ...RowPresenter.buildLinkRowProps(talk.link),
            ...(
               GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal(talk)
                  ? {
                     onNameClick: () => {
                        void GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal(talk);
                     },
                     nameButtonLabelTemplate: Strings.itinerary.panel.nameButtonSpeciesInfo,
                  }
                  : {}
            ),
            ...RowActionPresenter.buildRemoveRowProps(
               ScheduleItemKind.GUARDIANS_TALK.itemType,
               talk,
               onRemoveItem,
               { useSecondaryAction: false }
            ),
         }),
      });
   }

   static buildWildRows(
      wildEncounters = [],
      { onRemoveItem = null, rowIdScope } = {}
   ) {
      return RowBuilder.buildNamedRows(wildEncounters, {
         normalizeItem: ItineraryItemFormatter.normalizeWild,
         prepareItems: ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime,
         defaultName: Strings.entityLabels.wildEncounter,
         imageDirectory: 'wild-encounters',
         getName: WildEncounterSelectorModel.getWildEncounterName,
         getImageName: WildEncounterSelectorModel.getWildEncounterName,
         getNameSuffix: WildEncounterSelectorModel.getWildEncounterTitleSuffix,
         getMetaLines: (wild) => [
            RowPresenter.buildFieldLine(
               Strings.itinerary.selectors.meetingSpot,
               wild.meeting_spot
            ),
            RowPresenter.buildScheduledTimeFieldLine(wild),
         ],
         getAlertLine: RowAlertPresenter.buildWildRemovalReasonLine,
         extendRowProps: (wild) => ({
            ...RowPresenter.buildTitleLinkRowProps(wild.link),
            ...ItineraryPanelRowsBuilder.buildRowDescriptionProps(
               ScheduleItemKind.WILD_ENCOUNTER.itemType,
               wild,
               rowIdScope
            ),
            ...RowActionPresenter.buildRemoveRowProps(
               ScheduleItemKind.WILD_ENCOUNTER.itemType,
               wild,
               onRemoveItem
            ),
         }),
      });
   }
}
