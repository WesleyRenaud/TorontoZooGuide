import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { CreateScheduledOccurrenceSelector } from '../../../../scripts/itinerary/selectors/createScheduledOccurrenceSelector.js';
import { StoredSelectionNormalizer } from '../../../../scripts/itinerary/selectors/base/storedSelectionNormalizer.js';
import { ScheduledOccurrencePresenter } from '../../../../scripts/itinerary/scheduledOccurrencePresenter.js';
import { ScheduledOccurrenceSelectorFactory } from '../../../../scripts/itinerary/selectors/scheduledOccurrenceSelectorFactory.js';
import { ScheduledOccurrenceSorter } from '../../../../scripts/itinerary/scheduledOccurrenceSorter.js';
import { ScheduledOccurrenceTimeModel } from '../../../../scripts/itinerary/scheduledOccurrenceTimeModel.js';
import { SelectorControllerFactory } from '../../../../scripts/itinerary/selectors/selectorControllerFactory.js';
import { ItinerarySearchContext } from '../../../../scripts/itinerary/itinerarySearchContext.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { SelectionStore } from '../../../../scripts/itinerary/selectors/base/selectionStore.js';
import {
   GuardiansTalkScheduleItemKey,
} from '../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import {
   GuardiansTalkSelectorModel,
} from '../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { StorageKeys } from '../../../../scripts/itinerary/storageKeys.js';
import { createLocalStorageMock } from '../../helpers/localStorageMock.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION;
const NEW_WORLD_PRIMATES = 'New World Primates';
const TIME_11_30_AM = ZooClockTimeHelper.displayString(11, 30);
const TIME_12_00_PM = ZooClockTimeHelper.displayString(12, 0);

installDomTestHooks();


const STORAGE_KEY = StorageKeys.GUARDIANS_KEY;


function _createGuardiansTalkSelectionState() {
   return SelectionStore.createSelectorSelectionState({
      storageKey: STORAGE_KEY,
      getId: GuardiansTalkSelectorModel.getGuardiansTalkId,
      migrateSelected: CreateScheduledOccurrenceSelector.createScheduledOccurrenceMigration({
         emptyStoredFields: {
            location: '',
            start_time: '',
            end_time: '',
         },
         buildImageSrc: () => '',
         readStoredFields: GuardiansTalkSelectorModel.readGuardiansTalkStoredFields,
         getId: GuardiansTalkSelectorModel.getGuardiansTalkId,
      }),
      makeSelection: (row) => ({
         id: GuardiansTalkSelectorModel.getGuardiansTalkId(row),
         name: row.name,
         location: row.location ?? '',
         start_time: row.start_time ?? '',
         end_time: row.end_time ?? '',
      }),
   });
}


beforeEach(() => {
   globalThis.localStorage = createLocalStorageMock();
});


afterEach(() => {
   delete globalThis.localStorage;
});


test('Test_CreateScheduledOccurrenceMigration_TestItems_ExpectNormalizerWired', () => {
   const originalMigrate = StoredSelectionNormalizer.migrateStoredSelectionItems;
   const originalFromString = ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromString;
   const originalFromObject = ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromObject;
   const name = 'Talk';
   const emptyStoredFields = { region: '' };
   const includeLink = true;
   StoredSelectionNormalizer.migrateStoredSelectionItems = (items, options) => ({
      items,
      fromString: options.fromString(name),
      fromObject: options.fromObject({ name }),
   });
   ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromString = (item, options) => ({
      kind: 'string',
      item,
      emptyStoredFields: options.emptyStoredFields,
      image: options.buildImageSrc(item),
   });
   ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromObject = (item, options) => ({
      kind: 'object',
      item,
      includeLink: options.includeLink,
      id: options.getId(item),
   });

   using cleanup = deferCleanup(() => {
      StoredSelectionNormalizer.migrateStoredSelectionItems = originalMigrate;
      ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromString = originalFromString;
      ScheduledOccurrenceSelectorFactory.createStoredOccurrenceFromObject = originalFromObject;
   });

   const migrate = CreateScheduledOccurrenceSelector.createScheduledOccurrenceMigration({
      emptyStoredFields,
      buildImageSrc: (value) => `img:${value}`,
      includeLink,
      getId: (row) => row.name,
   });
   const migrated = migrate([name]);

   assert.deepEqual(migrated.items, [name]);
   assert.equal(migrated.fromString.item, name);
   assert.deepEqual(migrated.fromString.emptyStoredFields, emptyStoredFields);
   assert.equal(migrated.fromString.image, `img:${name}`);
   assert.equal(migrated.fromObject.item.name, name);
   assert.equal(migrated.fromObject.includeLink, includeLink);
   assert.equal(migrated.fromObject.id, name);
});


test('Test_CreateScheduledOccurrenceSelectorController_TestConfig_ExpectFactoryArgs', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalBuildImage = ScheduledOccurrencePresenter.buildOccurrenceDetailImageSrc;
   const originalMakeSelection = ScheduledOccurrenceSelectorFactory.createOccurrenceSelection;
   const originalSort = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime;
   const originalSubtitle = ScheduledOccurrencePresenter.buildOccurrenceSubtitle;
   const originalTimeRange = ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange;
   const originalGetContext = ItinerarySearchContext.getItineraryDateSearchContext;

   let captured;
   const controllerResult = { controller: true };
   const storageKey = 'talks';
   const searchFlag = 'includeGuardiansTalks';
   const imageDirectory = 'guardians-talks';
   const defaultTitle = 'Talk';
   const heading = 'Choose a talk';
   const query = 'tiger';
   const talkName = 'Amur Tiger';
   const region = 'Asia';
   const startTime = ZooClockTimeHelper.displayString(11, 0);
   const href = 'https://zoo.example/talk';
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return controllerResult;
   };
   ScheduledOccurrencePresenter.buildOccurrenceDetailImageSrc = (dir, name) => `${dir}/${name}.jpg`;
   ScheduledOccurrenceSelectorFactory.createOccurrenceSelection = (row) => ({ selected: row.name });
   ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = (rows) => rows;
   ScheduledOccurrencePresenter.buildOccurrenceSubtitle = ({ primaryValue, timeRange }) => (
      `${primaryValue}|${timeRange}`
   );
   ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange = (row) => row.start_time;
   ItinerarySearchContext.getItineraryDateSearchContext = () => ({ date: VisitDateValidator.isoDateString(2026, 1, 1) });

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      ScheduledOccurrencePresenter.buildOccurrenceDetailImageSrc = originalBuildImage;
      ScheduledOccurrenceSelectorFactory.createOccurrenceSelection = originalMakeSelection;
      ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime = originalSort;
      ScheduledOccurrencePresenter.buildOccurrenceSubtitle = originalSubtitle;
      ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange = originalTimeRange;
      ItinerarySearchContext.getItineraryDateSearchContext = originalGetContext;
   });

   const controller = CreateScheduledOccurrenceSelector.createScheduledOccurrenceSelectorController({
      mountEl: document.createElement('div'),
      storageKey,
      responseKey: 'guardiansTalks',
      searchFlag,
      imageDirectory,
      defaultTitle,
      heading,
      subtitle: 'Pick one',
      emptyText: 'None',
      getPrimaryValue: (row) => row.region,
      getLink: (row) => row.link,
      buildSelectionFields: () => ({}),
   });

   assert.deepEqual(controller, controllerResult);
   assert.equal(captured.storageKey, storageKey);
   assert.deepEqual(captured.buildSearchPayload(query), {
      query,
      [searchFlag]: true,
   });
   const rows = [{ name: 'A', start_time: ZooClockTimeHelper.displayString(10, 0) }];
   assert.deepEqual(captured.extractRows({ guardiansTalks: rows }), rows);
   assert.equal(captured.getTitle({ name: talkName }), talkName);
   assert.equal(captured.getTitle({}), defaultTitle);
   assert.equal(
      captured.getSubtitle({ region, start_time: startTime }),
      `${region}|${startTime}`
   );
   assert.equal(captured.getImageSrc({ name: talkName }), `${imageDirectory}/${talkName}.jpg`);
   assert.equal(
      captured.migrateSelected([talkName]).at(Position.FIRST).imageSrc,
      `${imageDirectory}/${talkName}.jpg`
   );
   assert.equal(captured.getInfoLink(), null);
   assert.deepEqual(captured.makeSelection({ name: talkName }), { selected: talkName });
   assert.equal(captured.getTitleHref({ link: href }), href);
   assert.equal(captured.getTitleHref({}), undefined);
   assert.equal(captured.onTitleClick, undefined);
});


test('Test_CreateScheduledOccurrenceSelectorController_TestNoLink_ExpectNullTitleHref', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
   });

   CreateScheduledOccurrenceSelector.createScheduledOccurrenceSelectorController({
      storageKey: 'talks',
      responseKey: 'guardiansTalks',
      searchFlag: 'includeGuardiansTalks',
      imageDirectory: 'guardians-talks',
      defaultTitle: 'Talk',
      heading: 'Choose',
      subtitle: 'Sub',
      emptyText: 'Empty',
      getPrimaryValue: () => null,
   });

   assert.equal(captured.getTitleHref, null);
});


test('Test_CreateScheduledOccurrenceSelectorController_TestRowImageSrc_ExpectUsesRow', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   let captured;
   const row = {
      name: 'Northern Bald Eagle',
      location: 'Tundra Trek',
   };
   const imageSrc = '../images/details/guardians-talks/tundra-trek/northern-bald-eagle.png';
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
   });

   CreateScheduledOccurrenceSelector.createScheduledOccurrenceSelectorController({
      storageKey: 'talks',
      responseKey: 'guardiansTalks',
      searchFlag: 'includeGuardiansTalks',
      imageDirectory: 'guardians-talks',
      defaultTitle: 'Talk',
      heading: 'Choose',
      subtitle: 'Sub',
      emptyText: 'Empty',
      getPrimaryValue: (item) => item.location,
      getImageSrc: () => imageSrc,
      buildSelectionFields: () => ({}),
   });

   assert.equal(captured.getImageSrc(row), imageSrc);
   assert.equal(captured.makeSelection(row).imageSrc, imageSrc);
});


test('Test_IsSelected_TestTalkWithoutId_ExpectCatalogWireId', () => {
   const name = NEW_WORLD_PRIMATES;
   const location = AMERICAS_PAVILION;
   const startTime = TIME_11_30_AM;
   const endTime = TIME_12_00_PM;
   const storedTalk = {
      name,
      location,
      start_time: startTime,
      end_time: endTime,
   };
   localStorage.setItem(STORAGE_KEY, JSON.stringify([storedTalk]));
   const catalogRow = {
      name,
      location,
      start_time: startTime,
      end_time: endTime,
   };
   const state = _createGuardiansTalkSelectionState();
   const catalogId = GuardiansTalkSelectorModel.getGuardiansTalkId(catalogRow);

   const isSelected = state.isSelected(catalogId);

   assert.equal(catalogId, GuardiansTalkScheduleItemKey.fromRow(catalogRow).toWire());
   assert.equal(isSelected, true);
   assert.equal(state.getSelectedSnapshot().at(Position.FIRST).id, catalogId);
});


test('Test_IsSelected_TestNameOnlyStoredId_ExpectUpgradedWire', () => {
   const name = NEW_WORLD_PRIMATES;
   const location = AMERICAS_PAVILION;
   const startTime = TIME_11_30_AM;
   const endTime = TIME_12_00_PM;
   localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify([
         {
            id: name,
            name,
            location,
            start_time: startTime,
            end_time: endTime,
         },
      ])
   );
   const state = _createGuardiansTalkSelectionState();
   const upgradedWire = new GuardiansTalkScheduleItemKey(name, startTime, endTime).toWire();

   const isSelected = state.isSelected(upgradedWire);

   assert.equal(isSelected, true);
   assert.equal(state.isSelected(name), false);
});
