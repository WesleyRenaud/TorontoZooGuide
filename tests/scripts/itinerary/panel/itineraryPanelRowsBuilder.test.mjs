import assert from 'node:assert/strict';
import test from 'node:test';

import { GuardiansTalkLinkedAnimalOpener } from '../../../../scripts/guardians/guardiansTalkLinkedAnimalOpener.js';
import { ItineraryItemFormatter } from '../../../../scripts/itinerary/panel/itineraryItemFormatter.js';
import { ItemRowDescriptionHelper } from '../../../../scripts/itinerary/panel/components/itemRowDescriptionHelper.js';
import { ItineraryPanelRowsBuilder } from '../../../../scripts/itinerary/panel/itineraryPanelRowsBuilder.js';
import { RowActionPresenter } from '../../../../scripts/itinerary/panel/rowActionPresenter.js';
import { RowAlertPresenter } from '../../../../scripts/itinerary/panel/rowAlertPresenter.js';
import { RowBuilder } from '../../../../scripts/itinerary/panel/rowBuilder.js';
import { RowPresenter } from '../../../../scripts/itinerary/panel/rowPresenter.js';
import { ScheduledOccurrenceSorter } from '../../../../scripts/itinerary/scheduledOccurrenceSorter.js';
import { AnimalSelectorModel } from '../../../../scripts/itinerary/selectors/animalSelector/animalSelectorModel.js';
import { GuardiansTalkSelectorModel } from '../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { TransportationSelectorModel } from '../../../../scripts/itinerary/selectors/transportationSelector/transportationSelectorModel.js';
import { WildEncounterSelectorModel } from '../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterSelectorModel.js';
import { SpeciesFragment } from '../../../../scripts/overlays/speciesFragment.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { Strings } from '../../../../scripts/strings.js';
import { NewTabLink } from '../../../../scripts/shared/newTabLink.js';
import { FormatString } from '../../../../scripts/strings/formatString.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import {
   DayPlannerBuilder,
} from '../../../../scripts/itinerary/panel/components/dayPlannerBuilder.js';
import { LikelihoodPresenter } from '../../../../scripts/likelihood/likelihoodPresenter.js';
import { SectionConfigs } from '../../../../scripts/itinerary/panel/sectionConfigs.js';
import {
   TransportationScheduleItemKey,
} from '../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';
import {
   allTextFor,
   imageSrcFor,
   installPanelRowsTestHooks,
   textFor,
} from '../../helpers/panelRowsTestSetup.mjs';

function _captureNamedRowConfig(methodName, items, options) {
   const originalBuildRows = RowBuilder.buildRows;
   const originalBuildNamedRows = RowBuilder.buildNamedRows;
   let captured = null;

   RowBuilder.buildRows = (sourceItems, config) => {
      captured = { sourceItems, config, via: 'buildRows' };
      return ['animal-row'];
   };
   RowBuilder.buildNamedRows = (sourceItems, config) => {
      captured = { sourceItems, config, via: 'buildNamedRows' };
      return ['named-row'];
   };

   using cleanup = deferCleanup(() => {
      RowBuilder.buildRows = originalBuildRows;
      RowBuilder.buildNamedRows = originalBuildNamedRows;
   });

   const result = ItineraryPanelRowsBuilder[methodName](items, options);
   return { result, captured };
}


installDomTestHooks();


installPanelRowsTestHooks();


test('Test_BuildAnimalRows_TestConfig_ExpectRowPropsWired', () => {
   const originalNormalize = ItineraryItemFormatter.normalizeAnimal;
   const originalUnique = RowBuilder.buildUniqueAnimals;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalSpecies = AnimalSelectorModel.getAnimalSpecies;
   const originalEnclosure = AnimalSelectorModel.getAnimalEnclosureName;
   const originalSubtitle = AnimalSelectorModel.getAnimalSubtitle;
   const originalAlert = RowAlertPresenter.buildAnimalAlert;
   const originalImage = RowPresenter.buildImageSrc;
   const originalMeta = RowPresenter.buildMetaLines;
   const originalActions = RowActionPresenter.buildRowScheduleActionProps;
   const originalOpen = SpeciesFragment.openAnimalSpeciesOverlay;
   const opens = [];
   const species = 'African Lion';
   const enclosureName = 'Africa Savanna';
   const imageSrc = 'img.png';
   const alertLine = 'alert';
   const animalRow = 'animal-row';
   ItineraryItemFormatter.normalizeAnimal = (item) => item;
   RowBuilder.buildUniqueAnimals = (items) => items;
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (items) => items;
   AnimalSelectorModel.getAnimalSpecies = () => species;
   AnimalSelectorModel.getAnimalEnclosureName = () => enclosureName;
   AnimalSelectorModel.getAnimalSubtitle = () => 'Subtitle';
   RowAlertPresenter.buildAnimalAlert = () => ({ line: alertLine, tone: 'warn' });
   RowPresenter.buildImageSrc = () => imageSrc;
   RowPresenter.buildMetaLines = (lines) => lines;
   RowActionPresenter.buildRowScheduleActionProps = (...args) => ({ actionArgs: args });
   SpeciesFragment.openAnimalSpeciesOverlay = (animal) => {
      opens.push(animal);
   };

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.normalizeAnimal = originalNormalize;
      RowBuilder.buildUniqueAnimals = originalUnique;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      AnimalSelectorModel.getAnimalSpecies = originalSpecies;
      AnimalSelectorModel.getAnimalEnclosureName = originalEnclosure;
      AnimalSelectorModel.getAnimalSubtitle = originalSubtitle;
      RowAlertPresenter.buildAnimalAlert = originalAlert;
      RowPresenter.buildImageSrc = originalImage;
      RowPresenter.buildMetaLines = originalMeta;
      RowActionPresenter.buildRowScheduleActionProps = originalActions;
      SpeciesFragment.openAnimalSpeciesOverlay = originalOpen;
   });

   const { result, captured } = _captureNamedRowConfig('buildAnimalRows', [{ species }], {
      onUnscheduleItem: () => {},
      onScheduleItem: () => {},
      onRemoveItem: () => {},
      rowIdScope: ItemRowDescriptionHelper.SCOPE_SCHEDULED,
   });
   const animal = { species, exhibit: enclosureName };
   const props = captured.config.buildRowProps(animal);

   assert.deepEqual(result, [animalRow]);
   assert.equal(captured.via, 'buildRows');
   assert.equal(props.species, species);
   assert.equal(props.enclosureName, enclosureName);
   assert.equal(props.imageSrc, imageSrc);
   assert.equal(props.alertLine, alertLine);
   assert.equal(props.actionArgs.at(Position.FIRST), ScheduleItemKind.ANIMAL.itemType);
   props.onNameClick();
   assert.equal(opens.length, Position.SECOND);
   assert.equal(
      props.nameButtonLabelTemplate,
      Strings.itinerary.panel.nameButtonSpeciesInfo
   );
   assert.equal(props.rowIdScope, ItemRowDescriptionHelper.SCOPE_SCHEDULED);
   assert.equal(props.rowItemType, ScheduleItemKind.ANIMAL.itemType);
   assert.equal(
      props.rowItemKey,
      ItemRowDescriptionHelper.readItemKey(ScheduleItemKind.ANIMAL.itemType, animal)
   );
   assert.equal(captured.config.normalizeItem, ItineraryItemFormatter.normalizeAnimal);
});


test('Test_BuildAnimalRows_TestTransportationOnlyAnimals_ExpectOmitted', () => {
   const lion = { species: 'African Lion' };
   const giraffe = { species: 'Masai Giraffe', added_by_transportation: true };

   const { captured } = _captureNamedRowConfig('buildAnimalRows', [lion, giraffe]);

   assert.deepEqual(captured.sourceItems, [lion]);
});


test('Test_BuildAttractionRows_TestConfig_ExpectNamedRows', () => {
   const originalNormalize = ItineraryItemFormatter.normalizeAttraction;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalField = RowPresenter.buildFieldLine;
   const originalApprox = RowPresenter.buildApproximateStartTimeFieldLine;
   const originalAlert = RowAlertPresenter.buildAttractionRemovalReasonLine;
   const originalTitleLink = RowPresenter.buildTitleLinkRowProps;
   const originalActions = RowActionPresenter.buildRowScheduleActionProps;
   const name = 'Conservation Carousel';
   const subtitle = 'Fun';
   const region = 'Americas';
   const price = '$5';
   const infoLink = '/i';
   const approx = 'approx';
   ItineraryItemFormatter.normalizeAttraction = (item) => item;
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (items) => items;
   RowPresenter.buildFieldLine = (label, value) => `${label}:${value}`;
   RowPresenter.buildApproximateStartTimeFieldLine = () => approx;
   RowAlertPresenter.buildAttractionRemovalReasonLine = () => 'alert';
   RowPresenter.buildTitleLinkRowProps = () => ({ titleLink: true });
   RowActionPresenter.buildRowScheduleActionProps = () => ({ actions: true });

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.normalizeAttraction = originalNormalize;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      RowPresenter.buildFieldLine = originalField;
      RowPresenter.buildApproximateStartTimeFieldLine = originalApprox;
      RowAlertPresenter.buildAttractionRemovalReasonLine = originalAlert;
      RowPresenter.buildTitleLinkRowProps = originalTitleLink;
      RowActionPresenter.buildRowScheduleActionProps = originalActions;
   });

   const { result, captured } = _captureNamedRowConfig(
      'buildAttractionRows',
      [{ name, subtitle, region, price, infoLink }],
      { onRemoveItem: () => {}, rowIdScope: ItemRowDescriptionHelper.SCOPE_LIST }
   );
   const attraction = { name, subtitle, region, price, infoLink };
   const metaLines = captured.config.getMetaLines({ subtitle, region, price });
   const extended = captured.config.extendRowProps(attraction);

   assert.deepEqual(result, ['named-row']);
   assert.equal(captured.via, 'buildNamedRows');
   assert.equal(captured.config.getName({ name }), name);
   assert.deepEqual(metaLines, [
      subtitle,
      RowPresenter.buildFieldLine('Location', region),
      RowPresenter.buildFieldLine('Price', price),
      approx,
   ]);
   assert.equal(extended.titleLink, true);
   assert.equal(extended.actions, true);
   assert.equal(extended.rowIdScope, ItemRowDescriptionHelper.SCOPE_LIST);
   assert.equal(extended.rowItemType, ScheduleItemKind.ATTRACTION.itemType);
   assert.equal(
      extended.rowItemKey,
      ItemRowDescriptionHelper.readItemKey(ScheduleItemKind.ATTRACTION.itemType, attraction)
   );
});


test('Test_BuildTransportationRows_TestConfig_ExpectNamedRows', () => {
   const originalNormalize = ItineraryItemFormatter.normalizeTransportation;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalName = TransportationSelectorModel.getTransportationName;
   const originalStations = TransportationSelectorModel.buildTransportationStationsLine;
   const originalApprox = RowPresenter.buildApproximateStartTimeFieldLine;
   const originalAlert = RowAlertPresenter.buildAttractionRemovalReasonLine;
   const originalTitleLink = RowPresenter.buildTitleLinkRowProps;
   const originalActions = RowActionPresenter.buildRowScheduleActionProps;
   const name = 'Zoomobile';
   const stationsLine = 'A → B';
   const approx = 'approx';
   ItineraryItemFormatter.normalizeTransportation = (item) => item;
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (items) => items;
   TransportationSelectorModel.getTransportationName = () => name;
   TransportationSelectorModel.buildTransportationStationsLine = () => stationsLine;
   RowPresenter.buildApproximateStartTimeFieldLine = () => approx;
   RowAlertPresenter.buildAttractionRemovalReasonLine = () => 'alert';
   RowPresenter.buildTitleLinkRowProps = () => ({ titleLink: true });
   RowActionPresenter.buildRowScheduleActionProps = () => ({ actions: true });

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.normalizeTransportation = originalNormalize;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      TransportationSelectorModel.getTransportationName = originalName;
      TransportationSelectorModel.buildTransportationStationsLine = originalStations;
      RowPresenter.buildApproximateStartTimeFieldLine = originalApprox;
      RowAlertPresenter.buildAttractionRemovalReasonLine = originalAlert;
      RowPresenter.buildTitleLinkRowProps = originalTitleLink;
      RowActionPresenter.buildRowScheduleActionProps = originalActions;
   });

   const { captured } = _captureNamedRowConfig('buildTransportationRows', [{ name }]);
   const metaLines = captured.config.getMetaLines({});

   assert.equal(captured.config.getName({}), name);
   assert.deepEqual(metaLines, [stationsLine, approx]);
});


test('Test_BuildGuardiansRows_TestLinkedAnimal_ExpectOnNameClick', () => {
   const originalNormalize = ItineraryItemFormatter.normalizeTalk;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalName = GuardiansTalkSelectorModel.getGuardiansTalkName;
   const originalSuffix = GuardiansTalkSelectorModel.getGuardiansTalkTitleSuffix;
   const originalField = RowPresenter.buildFieldLine;
   const originalScheduled = RowPresenter.buildScheduledTimeFieldLine;
   const originalAlert = RowAlertPresenter.buildGuardiansRemovalReasonLine;
   const originalRemove = RowActionPresenter.buildRemoveRowProps;
   const originalLinked = GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal;
   const originalOpen = GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal;
   const opens = [];
   const talkName = 'Amur Tiger';
   ItineraryItemFormatter.normalizeTalk = (item) => item;
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (items) => items;
   GuardiansTalkSelectorModel.getGuardiansTalkName = () => talkName;
   GuardiansTalkSelectorModel.getGuardiansTalkTitleSuffix = () => 'Talk';
   RowPresenter.buildFieldLine = (label, value) => `${label}:${value}`;
   RowPresenter.buildScheduledTimeFieldLine = () => 'time';
   RowAlertPresenter.buildGuardiansRemovalReasonLine = () => 'alert';
   RowActionPresenter.buildRemoveRowProps = () => ({ remove: true });
   GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal = () => ({ species: talkName });
   GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal = async (talk) => {
      opens.push(talk);
   };

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.normalizeTalk = originalNormalize;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      GuardiansTalkSelectorModel.getGuardiansTalkName = originalName;
      GuardiansTalkSelectorModel.getGuardiansTalkTitleSuffix = originalSuffix;
      RowPresenter.buildFieldLine = originalField;
      RowPresenter.buildScheduledTimeFieldLine = originalScheduled;
      RowAlertPresenter.buildGuardiansRemovalReasonLine = originalAlert;
      RowActionPresenter.buildRemoveRowProps = originalRemove;
      GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal = originalLinked;
      GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal = originalOpen;
   });

   const { captured } = _captureNamedRowConfig(
      'buildGuardiansRows',
      [{ name: talkName, location: 'Eurasia Wilds', link: '/t' }],
      { onRemoveItem: () => {} }
   );
   const props = captured.config.buildRowProps({
      name: talkName,
      location: 'Eurasia Wilds',
      link: '/t',
   });

   assert.equal(typeof props.onNameClick, 'function');
   props.onNameClick();
   assert.equal(opens.length, Position.SECOND);
   assert.equal(
      props.nameButtonLabelTemplate,
      Strings.itinerary.panel.nameButtonSpeciesInfo
   );
   assert.equal(props.remove, true);
});


test('Test_BuildWildRows_TestConfig_ExpectNamedRows', () => {
   const originalNormalize = ItineraryItemFormatter.normalizeWild;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalName = WildEncounterSelectorModel.getWildEncounterName;
   const originalSuffix = WildEncounterSelectorModel.getWildEncounterTitleSuffix;
   const originalField = RowPresenter.buildFieldLine;
   const originalScheduled = RowPresenter.buildScheduledTimeFieldLine;
   const originalAlert = RowAlertPresenter.buildWildRemovalReasonLine;
   const originalTitleLink = RowPresenter.buildTitleLinkRowProps;
   const originalRemove = RowActionPresenter.buildRemoveRowProps;
   const encounterName = 'Capybara';
   const meetingSpot = 'Spot';
   const link = '/w';
   ItineraryItemFormatter.normalizeWild = (item) => item;
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (items) => items;
   WildEncounterSelectorModel.getWildEncounterName = () => encounterName;
   WildEncounterSelectorModel.getWildEncounterTitleSuffix = () => 'Encounter';
   RowPresenter.buildFieldLine = (label, value) => `${label}:${value}`;
   RowPresenter.buildScheduledTimeFieldLine = () => 'time';
   RowAlertPresenter.buildWildRemovalReasonLine = () => 'alert';
   RowPresenter.buildTitleLinkRowProps = () => ({ titleLink: true });
   RowActionPresenter.buildRemoveRowProps = () => ({ remove: true });

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.normalizeWild = originalNormalize;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      WildEncounterSelectorModel.getWildEncounterName = originalName;
      WildEncounterSelectorModel.getWildEncounterTitleSuffix = originalSuffix;
      RowPresenter.buildFieldLine = originalField;
      RowPresenter.buildScheduledTimeFieldLine = originalScheduled;
      RowAlertPresenter.buildWildRemovalReasonLine = originalAlert;
      RowPresenter.buildTitleLinkRowProps = originalTitleLink;
      RowActionPresenter.buildRemoveRowProps = originalRemove;
   });

   const wild = { name: encounterName, meeting_spot: meetingSpot, link };
   const { captured } = _captureNamedRowConfig(
      'buildWildRows',
      [wild],
      { onRemoveItem: () => {}, rowIdScope: ItemRowDescriptionHelper.SCOPE_LIST }
   );
   const metaLines = captured.config.getMetaLines({ meeting_spot: meetingSpot });
   const extended = captured.config.extendRowProps(wild);

   assert.equal(captured.config.getName({}), encounterName);
   assert.equal(metaLines.at(Position.FIRST).includes(meetingSpot), true);
   assert.equal(extended.titleLink, true);
   assert.equal(extended.remove, true);
   assert.equal(extended.rowIdScope, ItemRowDescriptionHelper.SCOPE_LIST);
   assert.equal(extended.rowItemType, ScheduleItemKind.WILD_ENCOUNTER.itemType);
   assert.equal(
      extended.rowItemKey,
      ItemRowDescriptionHelper.readItemKey(ScheduleItemKind.WILD_ENCOUNTER.itemType, wild)
   );
});


test('Test_BuildAnimalRows_TestIncludeApproximateStartTime_ExpectTimeLine', () => {
   const animal = {
      species: 'African Lion',
      exhibit: 'Africa Savanna',
      start_time: '9:40 AM',
      end_time: '9:45 AM',
   };
   const timeLine = RowPresenter.buildApproximateStartTimeFieldLine(animal);
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([animal], {
      includeApproximateStartTime: true,
   });
   const metaLines = [];
   const metaNodes = row.querySelectorAll('.itin-panel-meta');

   for (let index = 0; index < metaNodes.length; index += 1) {
      metaLines.push(metaNodes[index].textContent);
   }

   assert.equal(timeLine.length > 0, true);
   assert.equal(metaLines.includes(timeLine), true);
});


test('Test_BuildAnimalRows_TestIncludeApproximateStartTimeWithoutStart_ExpectSubtitleOnly', () => {
   const animal = {
      species: 'African Lion',
      exhibit: 'Africa Savanna',
   };
   const timeLine = RowPresenter.buildApproximateStartTimeFieldLine(animal);
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([animal], {
      includeApproximateStartTime: true,
   });
   const metaLines = [];
   const metaNodes = row.querySelectorAll('.itin-panel-meta');

   for (let index = 0; index < metaNodes.length; index += 1) {
      metaLines.push(metaNodes[index].textContent);
   }

   assert.equal(timeLine, '');
   assert.equal(metaLines.length, 1);
});


test('Test_BuildAnimalRows_TestDefaultOptions_ExpectTimeLineOmitted', () => {
   const animal = {
      species: 'African Lion',
      exhibit: 'Africa Savanna',
      start_time: '9:40 AM',
      end_time: '9:45 AM',
   };
   const timeLine = RowPresenter.buildApproximateStartTimeFieldLine(animal);
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([animal]);
   const metaLines = [];
   const metaNodes = row.querySelectorAll('.itin-panel-meta');

   for (let index = 0; index < metaNodes.length; index += 1) {
      metaLines.push(metaNodes[index].textContent);
   }

   assert.equal(timeLine.length > 0, true);
   assert.equal(metaLines.includes(timeLine), false);
});


test('Test_BuildAnimalRows_TestUnscheduleHandler_ExpectAction', () => {
   const unscheduleCalls = [];
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'African Lion',
         exhibit: 'Africa Savanna',
         start_time: '1:00 PM',
         end_time: '1:30 PM',
      },
   ], {
      onUnscheduleItem: (request) => {
         unscheduleCalls.push(request);
      },
   });
   const button = row.querySelector('.itin-panel-item-action-btn');

   assert.equal(button?.textContent, Strings.itinerary.dayPlanner.unschedule);
   button?.click();
   assert.deepEqual(unscheduleCalls, [{
      itemType: 'animals',
      key: 'African Lion||Africa Savanna',
   }]);
});


test('Test_UnscheduledListRows_TestAnimalsAndAttractions_ExpectScheduleAndRemove', () => {
   const scheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         guardiansTalks: [
            {
               name: 'Amur Tiger',
               location: 'Eurasia Wilds',
               start_time: '1:30 PM',
               end_time: '2:00 PM',
               maximum_duration: 30,
            },
         ],
         wildEncounters: [],
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '1:00 PM',
               end_time: '1:30 PM',
            },
            {
               species: 'Giant Panda',
               exhibit: 'Eurasia Wilds',
            },
         ],
         attractions: [
            {
               name: 'Conservation Carousel',
               subtitle: 'Carousels are timeless and fun for all ages!',
            },
            {
               name: 'Zoomobile',
               subtitle: 'Ride the rails',
               start_time: '2:30 PM',
               end_time: '3:00 PM',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onScheduleItineraryItem: (pick) => {
               scheduleCalls.push(pick);
            },
            onUnscheduleItineraryItem: () => {},
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const dayItemsSections = [...planner.querySelectorAll('.itinerary-day-items-sections')];
   const scheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.scheduledTitle)
   ));
   const unscheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.unscheduledTitle)
   ));
   const scheduledButtons = scheduledList?.querySelectorAll('.itin-panel-item-action-btn') ?? [];
   const unscheduledButtons = unscheduledList?.querySelectorAll('.itin-panel-item-action-btn') ?? [];
   const pandaRow = [...(unscheduledList?.querySelectorAll('.itin-panel-item') ?? [])].find((row) => (
      allTextFor(row).includes('Giant Panda')
   ));
   const pandaButtons = pandaRow?.querySelectorAll('.itin-panel-item-action-btn') ?? [];

   assert.equal(scheduledButtons.length, 5);
   assert.equal(
      unscheduledList?.querySelectorAll('.itin-panel-item').length,
      2
   );
   assert.equal(unscheduledButtons.length, 4);
   assert.equal(
      unscheduledButtons.every((button) => (
         button.textContent === 'Schedule' || button.textContent === Strings.itinerary.dayPlanner.remove
      )),
      true
   );
   assert.deepEqual(
      [...pandaButtons].map((button) => button.textContent),
      ['Schedule', Strings.itinerary.dayPlanner.remove]
   );

   [...unscheduledButtons]
      .filter((button) => button.textContent === 'Schedule')
      .forEach((button) => {
         button.click();
      });

   assert.equal(scheduleCalls.length, 2);
   assert.equal(scheduleCalls[0].itemType, 'animals');
   assert.equal(scheduleCalls[0].row.species, 'Giant Panda');
   assert.equal(scheduleCalls[0].row.scheduleItemKind, 'animals');
   assert.equal(scheduleCalls[1].itemType, 'attractions');
   assert.equal(scheduleCalls[1].row.name, 'Conservation Carousel');
   assert.equal(scheduleCalls[1].row.scheduleItemKind, 'attractions');
   assert.equal(removeCalls.length, 0);
});


test('Test_BuildAnimalRows_TestRemoveHandler_ExpectAction', () => {
   const removeCalls = [];
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'Giant Panda',
         exhibit: 'Eurasia Wilds',
      },
   ], {
      onRemoveItem: (request) => {
         removeCalls.push(request);
      },
   });
   const button = row.querySelector('.itin-panel-item-action-btn');

   assert.equal(button?.textContent, Strings.itinerary.dayPlanner.remove);
   button?.click();
   assert.deepEqual(removeCalls, [{
      itemType: 'animals',
      key: 'Giant Panda||Eurasia Wilds',
   }]);
});


test('Test_BuildAnimalRows_TestScheduleHandler_ExpectAction', () => {
   const scheduleCalls = [];
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'Giant Panda',
         exhibit: 'Eurasia Wilds',
      },
   ], {
      onScheduleItem: (pick) => {
         scheduleCalls.push(pick);
      },
   });
   const button = row.querySelector('.itin-panel-item-action-btn');

   assert.equal(button?.textContent, 'Schedule');
   button?.click();
   assert.equal(scheduleCalls.length, 1);
   assert.equal(scheduleCalls[0].itemType, 'animals');
   assert.equal(scheduleCalls[0].row.species, 'Giant Panda');
   assert.equal(scheduleCalls[0].row.scheduleItemKind, 'animals');
});


test('Test_BuildAnimalRows_TestSameSpecies_ExpectSeparateViewingSpots', () => {
   const rows = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'Western Lowland Gorilla',
         exhibit: 'African Rainforest Pavilion',
         enclosure_name: 'Indoor',
         enclosure_type: 'Indoor',
      },
      {
         species: 'Western Lowland Gorilla',
         exhibit: 'African Rainforest Pavilion',
         enclosure_name: 'Outdoor',
         enclosure_type: 'Outdoor',
      },
   ]);

   assert.equal(rows.length, 2);
   assert.match(textFor(rows[0], '.itin-panel-name'), /Indoor/);
   assert.match(textFor(rows[1], '.itin-panel-name'), /Outdoor/);
   assert.equal(
      textFor(rows[0], '.itin-panel-meta'),
      'African Rainforest Pavilion'
   );
   assert.equal(
      textFor(rows[1], '.itin-panel-meta'),
      'African Rainforest Pavilion'
   );
});


test('Test_BuildAnimalRows_TestDuplicateExhibits_ExpectDedupedWithAlerts', () => {
   const rows = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'African Lion',
         exhibit: 'Africa Savanna',
         likelihoodBefore: 90,
         likelihoodAfter: 60,
      },
      {
         species: ' african lion ',
         exhibit: 'Africa Savanna',
      },
      {
         species: 'African Lion',
         exhibit: 'Indo-Malaya Outdoor',
      },
   ]);

   assert.equal(rows.length, 2);
   assert.equal(
      imageSrcFor(rows[0]),
      'images/details/animals/africa-savanna/african-lion.png'
   );
   assert.equal(textFor(rows[0], '.itin-panel-name'), 'African Lion');
   assert.ok(
      rows[0].querySelector('.itin-panel-name')?.querySelector('.species-link'),
      'animal names should open species detail overlay'
   );
   assert.equal(textFor(rows[0], '.itin-panel-meta'), 'Africa Savanna');
   assert.equal(
      textFor(rows[0], '.itin-panel-alert'),
      Strings.itinerary.removedItems.projectedVisibilityChanged(
         LikelihoodPresenter.formatDisplayedLikelihood(90),
         LikelihoodPresenter.formatDisplayedLikelihood(60)
      )
   );
   assert.equal(textFor(rows[1], '.itin-panel-name'), 'African Lion');
   assert.equal(textFor(rows[1], '.itin-panel-meta'), 'Indo-Malaya Outdoor');
});


test('Test_AnimalSection_TestDeduplicatedRows_ExpectMatchingCount', () => {
   const [animalSection] = SectionConfigs.buildSectionConfigs({
      animals: [
         {
            species: 'African Lion',
            exhibit: 'Africa Savanna',
         },
         {
            species: ' african lion ',
            exhibit: 'Africa Savanna',
         },
         {
            species: 'African Lion',
            exhibit: 'Indo-Malaya Outdoor',
         },
      ],
   }, {
      keys: ['animals'],
   });

   assert.equal(animalSection.count, 2);
   assert.equal(animalSection.children.length, 2);
});


test('Test_AttractionSection_TestAddedAsAttractionTransportation_ExpectIncluded', () => {
   const [attractionSection] = SectionConfigs.buildSectionConfigs({
      attractions: [{ name: 'Conservation Carousel' }],
      transportations: [
         {
            name: 'Zoomobile',
            added_as_attraction: true,
            legs: [
               { from_station: 'Main Station', to_station: 'Canadian Domain' },
               { from_station: 'Canadian Domain', to_station: 'Wildlife Health' },
            ],
         },
         { name: 'Zoo Shuttle', added_as_attraction: false },
      ],
   }, {
      keys: ['attractions'],
   });

   assert.equal(attractionSection.count, 2);
   assert.deepEqual(
      attractionSection.children.map((row) => textFor(row, '.itin-panel-name')),
      ['Conservation Carousel', 'Zoomobile']
   );
   assert.match(
      allTextFor(attractionSection.children[1]),
      /Main Station → Wildlife Health/
   );
});


test('Test_TransportationSection_TestPureTransportations_ExpectNoScheduleActions', () => {
   const scheduleCalls = [];
   const removeCalls = [];
   const [transportationSection] = SectionConfigs.buildSectionConfigs({
      transportations: [
         {
            name: 'Zoomobile',
            added_as_attraction: false,
            main_station: 'Main Zoomobile Station',
         },
         {
            name: 'Zoo Shuttle',
            added_as_attraction: true,
         },
      ],
   }, {
      keys: ['transportations'],
      onScheduleItem: (pick) => {
         scheduleCalls.push(pick);
      },
      onRemoveItem: (request) => {
         removeCalls.push(request);
      },
   });

   assert.equal(transportationSection.count, 1);
   assert.deepEqual(
      transportationSection.children.map((row) => textFor(row, '.itin-panel-name')),
      ['Zoomobile']
   );
   assert.doesNotMatch(
      allTextFor(transportationSection.children[0]),
      /round trip|Main Zoomobile Station/
   );

   const buttons = [
      ...(transportationSection.children[0]?.querySelectorAll('.itin-panel-item-action-btn') ?? []),
   ];
   assert.deepEqual(
      buttons.map((button) => button.textContent),
      [Strings.itinerary.dayPlanner.remove]
   );

   buttons[0]?.click();
   assert.equal(scheduleCalls.length, 0);
   assert.deepEqual(removeCalls, [{
      itemType: 'transportations',
      key: new TransportationScheduleItemKey('Zoomobile', false).toWire(),
   }]);
});


test('Test_AttractionSection_TestUnscheduledRoundTrip_ExpectMainStationLine', () => {
   const [attractionSection] = SectionConfigs.buildSectionConfigs({
      attractions: [],
      transportations: [
         {
            name: 'Zoomobile',
            added_as_attraction: true,
            main_station: 'Main Zoomobile Station',
            legs: [],
         },
      ],
   }, {
      keys: ['attractions'],
   });

   assert.match(
      allTextFor(attractionSection.children[0]),
      /Main Zoomobile Station \(round trip\)/
   );
});


test('Test_TransportationStationLine_TestRoundTrip_ExpectMarked', () => {
   const [attractionSection] = SectionConfigs.buildSectionConfigs({
      attractions: [],
      transportations: [
         {
            name: 'Zoomobile',
            added_as_attraction: true,
            legs: [
               {
                  from_station: 'Main Zoomobile Station',
                  to_station: 'Canadian Domain',
               },
               {
                  from_station: 'Canadian Domain',
                  to_station: 'Main Zoomobile Station',
               },
            ],
         },
      ],
   }, {
      keys: ['attractions'],
   });

   assert.match(
      allTextFor(attractionSection.children[0]),
      /Main Zoomobile Station \(round trip\)/
   );
   assert.doesNotMatch(
      allTextFor(attractionSection.children[0]),
      /Main Zoomobile Station → Main Zoomobile Station/
   );
});


test('Test_AnimalRows_TestScheduledStartTimes_ExpectOmitted', () => {
   const [animalRow] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'African Lion',
         exhibit: 'Africa Savanna',
         start_time: '14:28',
         end_time: '14:36',
      },
   ]);
   const [attractionRow] = ItineraryPanelRowsBuilder.buildAttractionRows([
      {
         name: 'Zoomobile',
         start_time: '2:23 PM',
         end_time: '2:35 PM',
      },
   ]);

   assert.equal(animalRow.querySelectorAll('.itin-panel-meta').length, 1);
   assert.equal(
      animalRow.querySelectorAll('.itin-panel-meta')[0].textContent.includes('Time:'),
      false
   );
   assert.equal(
      attractionRow.querySelectorAll('.itin-panel-meta')[0].textContent,
      'Time: ~2:25 PM'
   );
});


test('Test_BuildAttractionRows_TestSeededMetadata_ExpectRemovalReason', () => {
   const [row] = ItineraryPanelRowsBuilder.buildAttractionRows([
      {
         name: 'Conservation Carousel',
         subtitle: 'Carousels are timeless and fun for all ages!',
         region: 'Front Courtyard',
         price: 'Extra charge',
         removalReason: 'The Conservation Carousel is temporarily closed.',
      },
   ]);

   assert.equal(textFor(row, '.itin-panel-name'), 'Conservation Carousel');
   assert.equal(
      row.querySelector('.itin-panel-name')?.querySelector('.species-link'),
      null
   );
   assert.equal(
      imageSrcFor(row),
      'images/details/attractions/conservation-carousel.png'
   );
   assert.equal(textFor(row, '.itin-panel-meta'), 'Carousels are timeless and fun for all ages!');
   assert.match(allTextFor(row), /Location: Front Courtyard/);
   assert.equal(
      textFor(row, '.itin-panel-alert'),
      'Not available on this date: The Conservation Carousel is temporarily closed.'
   );
});


test('Test_BuildGuardiansAndWildRows_TestScheduleMetadata_ExpectRendered', () => {
   const [talkRow] = ItineraryPanelRowsBuilder.buildGuardiansRows([
      {
         name: 'Amur Tiger',
         location: 'Eurasia Wilds',
         start_time: '13:30',
         end_time: '14:00',
      },
   ]);
   const [wildRow] = ItineraryPanelRowsBuilder.buildWildRows([
      {
         name: 'African Rainforest',
         meeting_spot: 'Wild Encounter - Africa Meeting Spot',
         start_time: '14:00',
         end_time: '14:45',
      },
   ]);

   assert.equal(textFor(talkRow, '.itin-panel-name'), 'Amur Tiger Meet The Guardians Talk');
   assert.equal(
      talkRow.querySelector('.itin-panel-name')?.querySelector('.species-link'),
      null
   );
   assert.equal(
      imageSrcFor(talkRow),
      'images/details/guardians-talks/eurasia-wilds/amur-tiger.png'
   );
   assert.equal(textFor(talkRow, '.itin-panel-meta'), 'Location: Eurasia Wilds');
   assert.equal(
      talkRow.querySelectorAll('.itin-panel-meta')[1].textContent,
      'Time: 1:30 PM - 2:00 PM'
   );
   assert.equal(textFor(wildRow, '.itin-panel-name'), 'African Rainforest Wild Encounter');
   assert.equal(
      wildRow.querySelector('.itin-panel-name')?.querySelector('.species-link'),
      null
   );
   assert.equal(
      imageSrcFor(wildRow),
      'images/details/wild-encounters/african-rainforest.png'
   );
   assert.equal(
      textFor(wildRow, '.itin-panel-meta'),
      'Meeting Spot: Wild Encounter - Africa Meeting Spot'
   );
   assert.equal(
      wildRow.querySelectorAll('.itin-panel-meta')[1].textContent,
      'Time: 2:00 PM - 2:45 PM'
   );
});


test('Test_BuildWildRows_TestUrlPresent_ExpectLinkedTitle', () => {
   const [wildRow] = ItineraryPanelRowsBuilder.buildWildRows([
      {
         name: 'African Rainforest',
         meeting_spot: 'Wild Encounter - Africa Meeting Spot',
         link: 'https://www.torontozoo.com/wildencounters/african-rainforest',
      },
   ]);

   assert.ok(
      wildRow.querySelector('.itin-panel-name')?.querySelector('.species-link')
   );
   assert.equal(
      wildRow.querySelector('.itin-panel-name')?.querySelector('.species-link')
         ?.textContent,
      'African Rainforest'
   );
   assert.equal(
      textFor(wildRow, '.itin-panel-name'),
      'African Rainforest Wild Encounter'
   );
   assert.equal(wildRow.querySelector('.itin-panel-link'), null);
});


test('Test_ScheduledItemRowBuilders_TestStartTime_ExpectSorted', () => {
   const animalRows = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'Late Animal',
         exhibit: 'Eurasia Wilds',
         start_time: '1:30 PM',
         end_time: '2:00 PM',
      },
      {
         species: 'Early Animal',
         exhibit: 'Africa Savanna',
         start_time: '10:00 AM',
         end_time: '10:30 AM',
      },
   ]);
   const attractionRows = ItineraryPanelRowsBuilder.buildAttractionRows([
      {
         name: 'Afternoon Attraction',
         start_time: '14:00',
         end_time: '14:30',
      },
      {
         name: 'Morning Attraction',
         start_time: '11:00',
         end_time: '11:30',
      },
   ]);
   const talkRows = ItineraryPanelRowsBuilder.buildGuardiansRows([
      {
         name: 'Late Talk',
         location: 'Eurasia Wilds',
         start_time: '1:30 PM',
      },
      {
         name: 'Early Talk',
         location: 'Africa Savanna',
         start_time: '10:00 AM',
      },
   ]);
   const wildRows = ItineraryPanelRowsBuilder.buildWildRows([
      {
         name: 'Afternoon Encounter',
         meeting_spot: 'Wild Encounter - Africa Meeting Spot',
         start_time: '14:00',
      },
      {
         name: 'Morning Encounter',
         meeting_spot: 'Wild Encounter - Australasia Meeting Spot',
         start_time: '11:00',
      },
   ]);

   assert.deepEqual(
      animalRows.map((row) => textFor(row, '.itin-panel-name')),
      ['Early Animal', 'Late Animal']
   );
   assert.deepEqual(
      attractionRows.map((row) => textFor(row, '.itin-panel-name')),
      ['Morning Attraction', 'Afternoon Attraction']
   );
   assert.deepEqual(
      talkRows.map((row) => textFor(row, '.itin-panel-name')),
      ['Early Talk Meet The Guardians Talk', 'Late Talk Meet The Guardians Talk']
   );
   assert.deepEqual(
      wildRows.map((row) => textFor(row, '.itin-panel-name')),
      ['Morning Encounter Wild Encounter', 'Afternoon Encounter Wild Encounter']
   );
});


test('Test_BuildAnimalRows_TestAlreadyScheduled_ExpectOmitSchedule', () => {
   const scheduleCalls = [];
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'African Lion',
         exhibit: 'Africa Savanna',
         start_time: '1:00 PM',
         end_time: '1:30 PM',
      },
   ], {
      onScheduleItem: (pick) => {
         scheduleCalls.push(pick);
      },
      onUnscheduleItem: () => {},
   });
   const buttonLabels = [...row.querySelectorAll('.itin-panel-item-action-btn')]
      .map((button) => button.textContent);

   assert.equal(buttonLabels.includes('Schedule'), false);
   assert.equal(scheduleCalls.length, 0);
});


test('Test_BuildAnimalRows_TestUnscheduled_ExpectOmitUnschedule', () => {
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: 'Giant Panda',
         exhibit: 'Eurasia Wilds',
      },
   ], {
      onUnscheduleItem: () => {},
   });
   const buttonLabels = [...row.querySelectorAll('.itin-panel-item-action-btn')]
      .map((button) => button.textContent);

   assert.equal(buttonLabels.includes(Strings.itinerary.dayPlanner.unschedule), false);
});


test('Test_BuildAttractionRows_TestBlankId_ExpectOmitActions', () => {
   const [row] = ItineraryPanelRowsBuilder.buildAttractionRows([
      {
         name: '   ',
         start_time: '1:00 PM',
         end_time: '1:30 PM',
      },
   ], {
      onUnscheduleItem: () => {},
      onRemoveItem: () => {},
   });

   assert.equal(row.querySelectorAll('.itin-panel-item-action-btn').length, 0);
});


test('Test_BuildGuardiansRows_TestBlankName_ExpectOmitRemove', () => {
   const removeCalls = [];
   const [row] = ItineraryPanelRowsBuilder.buildGuardiansRows([
      {
         name: '   ',
         location: 'Eurasia Wilds',
      },
   ], {
      onRemoveItem: (request) => {
         removeCalls.push(request);
      },
   });

   assert.equal(row.querySelectorAll('.itin-panel-item-action-btn').length, 0);
   assert.equal(removeCalls.length, 0);
});


test('Test_BuildGuardiansRows_TestLinkedAnimal_ExpectConditionalLink', () => {
   const [linkedRow, plainRow] = ItineraryPanelRowsBuilder.buildGuardiansRows([
      {
         name: 'African Lion',
         location: 'Africa Savanna',
         linked_animals: [
            { species: 'African Lion', exhibit: 'Africa Savanna' },
         ],
      },
      {
         name: 'Guardians of Plants',
         location: 'Greenhouse',
         linked_animals: [],
      },
   ]);

   assert.ok(
      linkedRow.querySelector('.itin-panel-name')?.querySelector('.species-link'),
      'talks with linked animals should open the animal overlay'
   );
   assert.equal(
      linkedRow.querySelector('.itin-panel-name')?.querySelector('.species-link')
         ?.textContent,
      'African Lion'
   );
   assert.equal(
      textFor(linkedRow, '.itin-panel-name'),
      'African Lion Meet The Guardians Talk'
   );
   assert.equal(
      plainRow.querySelector('.itin-panel-name')?.querySelector('.species-link'),
      null
   );
   assert.equal(
      textFor(plainRow, '.itin-panel-name'),
      'Guardians of Plants Meet The Guardians Talk'
   );
});


test('Test_BuildAnimalRows_TestInvalidAssetPath_ExpectOmitImage', () => {
   const [row] = ItineraryPanelRowsBuilder.buildAnimalRows([
      {
         species: '!!!',
         exhibit: 'Africa Savanna',
      },
   ]);

   assert.equal(imageSrcFor(row), '');
});


test('Test_BuildAttractionRows_TestInfoLink_ExpectNewTabTitleLink', () => {
   const [row] = ItineraryPanelRowsBuilder.buildAttractionRows([
      {
         name: 'Conservation Carousel',
         info_link: 'https://www.torontozoo.com/tickets/carousel',
      },
   ]);
   const titleLink = row.querySelector('.itin-panel-name')?.querySelector('.species-link');

   assert.ok(titleLink);
   assert.equal(titleLink.textContent, 'Conservation Carousel');
   assert.equal(row.querySelector('.itin-panel-link'), null);

   assert.equal(titleLink.tagName, 'a');
   assert.equal(titleLink.href, 'https://www.torontozoo.com/tickets/carousel');
   assert.equal(titleLink.target, NewTabLink.TARGET);
   assert.equal(titleLink.getAttribute('role'), null);
   assert.equal(
      titleLink.getAttribute('aria-label'),
      NewTabLink.withNewTabHint(FormatString.formatString(
         Strings.itinerary.panel.nameButtonInfo,
         { name: titleLink.textContent }
      ))
   );
});
