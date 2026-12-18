import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ConsoleOperationsClient } from '../../../../scripts/api/consoleOperationsClient.js';
import { ConsoleOptionsLoader } from '../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleOptionsLoaderHelper } from '../../../../scripts/consoleOperations/options/consoleOptionsLoaderHelper.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const ENTRANCE_RESTROOM = 'Entrance Restroom';
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO;
const MARABOU_STORK = TestPlaces.animals.MARABOU_STORK;
const WHITE_RHINO_VIEWING = 'White Rhino Viewing';

async function _withCachedLoader(run) {
   const original = ConsoleOptionsLoaderHelper.loadCachedOptions;
   const cached = ['ok'];
   let captured;

   ConsoleOptionsLoaderHelper.loadCachedOptions = async (args) => {
      captured = args;
      return cached;
   };

   using cleanup = deferCleanup(() => {
      ConsoleOptionsLoaderHelper.loadCachedOptions = original;
   });

   await run({ cached, getCaptured: () => captured });
}


test('Test_LoadSpecies_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadSpecies();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'species');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getSpeciesOptions);
      assert.equal(getCaptured().resultKey, 'species');
   });
});


test('Test_LoadExhibits_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadExhibits();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'exhibits');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getExhibitOptions);
      assert.equal(getCaptured().resultKey, 'exhibits');
   });
});


test('Test_LoadRestaurants_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadRestaurants();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'restaurants');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getRestaurantNameOptions);
      assert.equal(getCaptured().resultKey, 'restaurants');
   });
});


test('Test_LoadRestrooms_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadRestrooms();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'restrooms');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getRestroomNameOptions);
      assert.equal(getCaptured().resultKey, 'restrooms');
   });
});


test('Test_LoadGiftShops_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadGiftShops();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'giftShops');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getGiftShopNameOptions);
      assert.equal(getCaptured().resultKey, 'gift_shops');
   });
});


test('Test_LoadClosedForSeasonAttractions_TestClientResult_ExpectAttractions', async () => {
   const attractions = [TestPlaces.attractions.CONSERVATION_CAROUSEL];
   const originalGet = ConsoleOperationsClient.getClosedForSeasonAttractionNames;
   ConsoleOperationsClient.getClosedForSeasonAttractionNames = async () => ({ attractions });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getClosedForSeasonAttractionNames = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedForSeasonAttractions();

   assert.deepEqual(loaded, attractions);
});


test('Test_LoadClosedForSeasonRestaurants_TestClientResult_ExpectRestaurants', async (t) => {
   const restaurants = [TestPlaces.restaurants.AFRICA_RESTAURANT];
   const originalGet = ConsoleOperationsClient.getClosedForSeasonRestaurantNames;
   ConsoleOperationsClient.getClosedForSeasonRestaurantNames = async () => ({ restaurants });
   t.after(() => {
      ConsoleOperationsClient.getClosedForSeasonRestaurantNames = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedForSeasonRestaurants();

   assert.deepEqual(loaded, restaurants);
});


test('Test_LoadClosedForSeasonGiftShops_TestClientResult_ExpectGiftShops', async (t) => {
   const giftShops = [TestPlaces.giftShops.ZOOTIQUE];
   const originalGet = ConsoleOperationsClient.getClosedForSeasonGiftShopNames;
   ConsoleOperationsClient.getClosedForSeasonGiftShopNames = async () => ({ gift_shops: giftShops });
   t.after(() => {
      ConsoleOperationsClient.getClosedForSeasonGiftShopNames = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedForSeasonGiftShops();

   assert.deepEqual(loaded, giftShops);
});


test('Test_LoadAttractions_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadAttractions();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'attractions');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getAttractionNameOptions);
      assert.equal(getCaptured().resultKey, ScheduleItemKind.ATTRACTION.itemType);
   });
});


test('Test_LoadTransportations_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadTransportations();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'transportations');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getTransportationNameOptions);
      assert.equal(getCaptured().resultKey, 'transportations');
   });
});


test('Test_LoadTransportationStations_TestNoTransportation_ExpectEmptyPayload', async () => {
   const stations = [TestPlaces.transportation.MAIN_ZOOMOBILE_STATION];
   const originalGet = ConsoleOperationsClient.getTransportationStationNameOptions;
   const payloads = [];
   ConsoleOperationsClient.getTransportationStationNameOptions = async (payload) => {
      payloads.push(payload);
      return { transportation_stations: stations };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getTransportationStationNameOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadTransportationStations();

   assert.deepEqual(loaded, stations);
   assert.deepEqual(payloads, [{}]);
});


test('Test_LoadTransportationStations_TestWithTransportation_ExpectTransportationPayload', async () => {
   const stations = [TestPlaces.transportation.MAIN_ZOOMOBILE_STATION];
   const originalGet = ConsoleOperationsClient.getTransportationStationNameOptions;
   const payloads = [];
   ConsoleOperationsClient.getTransportationStationNameOptions = async (payload) => {
      payloads.push(payload);
      return { transportation_stations: stations };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getTransportationStationNameOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadTransportationStations('Zoomobile');

   assert.deepEqual(loaded, stations);
   assert.deepEqual(payloads, [{ transportation: 'Zoomobile' }]);
});


test('Test_LoadWildEncounters_TestDelegation_ExpectCachedLoaderArgs', async () => {
   await _withCachedLoader(async ({ cached, getCaptured }) => {
      const options = await ConsoleOptionsLoader.loadWildEncounters();

      assert.equal(options, cached);
      assert.equal(getCaptured().cacheKey, 'wildEncounters');
      assert.equal(getCaptured().fetchOptions, ConsoleOperationsClient.getWildEncounterNameOptions);
      assert.equal(getCaptured().resultKey, ScheduleItemKind.WILD_ENCOUNTER.itemType);
   });
});


test('Test_LoadClosedExhibits_TestClientResult_ExpectExhibits', async () => {
   const exhibits = [TestPlaces.exhibits.CANADIAN_DOMAIN, KIDS_ZOO];
   const originalGet = ConsoleOperationsClient.getClosedExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getClosedExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getClosedExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedExhibits();

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{}]);
});


test('Test_LoadClosedForSeasonExhibits_TestClientResult_ExpectSeasonPayloadAndExhibits', async (t) => {
   const exhibits = [KIDS_ZOO];
   const originalGet = ConsoleOperationsClient.getClosedExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getClosedExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };
   t.after(() => {
      ConsoleOperationsClient.getClosedExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedForSeasonExhibits();

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{ forSeasonOnly: true }]);
});


test('Test_LoadClosedRestrooms_TestClientResult_ExpectRestrooms', async () => {
   const restrooms = [ENTRANCE_RESTROOM, 'Africa Restaurant Restroom'];
   const originalGet = ConsoleOperationsClient.getClosedRestroomOptions;
   ConsoleOperationsClient.getClosedRestroomOptions = async () => ({ restrooms });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getClosedRestroomOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedRestrooms();

   assert.deepEqual(loaded, restrooms);
});


test('Test_LoadAlertRestrooms_TestClientResult_ExpectRestrooms', async () => {
   const restrooms = [ENTRANCE_RESTROOM, 'Splash Island Restroom'];
   const originalGet = ConsoleOperationsClient.getRestroomAlertOptions;
   ConsoleOperationsClient.getRestroomAlertOptions = async () => ({ restrooms });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getRestroomAlertOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadAlertRestrooms();

   assert.deepEqual(loaded, restrooms);
});


test('Test_LoadClosedTransportationStations_TestClientResult_ExpectStations', async () => {
   const stations = [TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION, TestPlaces.transportation.MAIN_ZOOMOBILE_STATION];
   const originalGet = ConsoleOperationsClient.getClosedTransportationStationOptions;
   ConsoleOperationsClient.getClosedTransportationStationOptions = async () => ({
      transportation_stations: stations,
   });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getClosedTransportationStationOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadClosedTransportationStations();

   assert.deepEqual(loaded, stations);
});


test('Test_LoadOffDisplayExhibits_TestNoSpecies_ExpectExhibits', async () => {
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getOffDisplayExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getOffDisplayExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getOffDisplayExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadOffDisplayExhibits();

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{}]);
});


test('Test_LoadOffDisplayExhibits_TestSpecies_ExpectExhibits', async () => {
   const species = AFRICAN_LION;
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getOffDisplayExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getOffDisplayExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getOffDisplayExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadOffDisplayExhibits(species);

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{ species }]);
});


test('Test_LoadOffDisplayViewingScopes_TestClientResult_ExpectScopes', async () => {
   const species = TestPlaces.animals.SUMATRAN_ORANGUTAN;
   const exhibit = TestPlaces.exhibits.INDO_MALAYA_PAVILION;
   const viewingScopes = [
      { enclosureName: TestPlaces.enclosures.INDOOR, label: TestPlaces.enclosures.INDOOR },
      { enclosureName: TestPlaces.enclosures.OUTDOOR, label: TestPlaces.enclosures.OUTDOOR },
   ];
   const originalGet = ConsoleOperationsClient.getOffDisplayViewingScopeOptions;
   const payloads = [];
   ConsoleOperationsClient.getOffDisplayViewingScopeOptions = async (payload) => {
      payloads.push(payload);
      return { viewingScopes };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getOffDisplayViewingScopeOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadOffDisplayViewingScopes({ species, exhibit });

   assert.deepEqual(loaded, viewingScopes);
   assert.deepEqual(payloads, [{ species, exhibit }]);
});


test('Test_LoadVisibilityScheduleExhibits_TestNoSpecies_ExpectExhibits', async () => {
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadVisibilityScheduleExhibits();

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{}]);
});


test('Test_LoadVisibilityScheduleExhibits_TestSpecies_ExpectExhibits', async () => {
   const species = AFRICAN_LION;
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadVisibilityScheduleExhibits(species);

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{ species }]);
});


test('Test_LoadScheduledWildEncounters_TestClientResult_ExpectEncounters', async () => {
   const encounters = [TestPlaces.encounters.GIRAFFE_ENCOUNTER, 'Kangaroo Encounter'];
   const originalGet = ConsoleOperationsClient.getWildEncounterScheduleOptions;
   ConsoleOperationsClient.getWildEncounterScheduleOptions = async () => ({
      wild_encounters: encounters,
   });

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getWildEncounterScheduleOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadScheduledWildEncounters();

   assert.deepEqual(loaded, encounters);
});


test('Test_LoadViewingAlertExhibits_TestNoSpecies_ExpectExhibits', async () => {
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadViewingAlertExhibits();

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{}]);
});


test('Test_LoadViewingAlertExhibits_TestSpecies_ExpectExhibits', async () => {
   const species = AFRICAN_LION;
   const exhibits = [AFRICA_SAVANNA, EURASIA_WILDS];
   const originalGet = ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions;
   const payloads = [];
   ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadViewingAlertExhibits(species);

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{ species }]);
});


test('Test_LoadExhibitsForSpecies_TestClientResult_ExpectExhibits', async () => {
   const species = AFRICAN_LION;
   const exhibits = [AFRICA_SAVANNA];
   const originalGet = ConsoleOperationsClient.getExhibitsForSpecies;
   ConsoleOperationsClient.getExhibitsForSpecies = async (payload) => {
      assert.deepEqual(payload, { species });
      return { exhibits };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getExhibitsForSpecies = originalGet;
   });

   const loaded = await ConsoleOptionsLoader.loadExhibitsForSpecies(species);

   assert.deepEqual(loaded, exhibits);
});


test('Test_LoadOffDisplayForSeasonExhibits_TestSpecies_ExpectSeasonOnlyPayload', async (t) => {
   const species = MARABOU_STORK;
   const exhibits = [AFRICA_SAVANNA];
   const originalGet = ConsoleOperationsClient.getOffDisplayExhibitOptions;
   const payloads = [];
   t.after(() => {
      ConsoleOperationsClient.getOffDisplayExhibitOptions = originalGet;
   });
   ConsoleOperationsClient.getOffDisplayExhibitOptions = async (payload) => {
      payloads.push(payload);
      return { exhibits };
   };

   const loaded = await ConsoleOptionsLoader.loadOffDisplayForSeasonExhibits(species);

   assert.deepEqual(loaded, exhibits);
   assert.deepEqual(payloads, [{ species, forSeasonOnly: true }]);
});


test('Test_LoadOffDisplayForSeasonViewingScopes_TestSpeciesAndExhibit_ExpectSeasonOnlyPayload', async (t) => {
   const species = MARABOU_STORK;
   const exhibit = AFRICA_SAVANNA;
   const viewingScopes = [{ enclosureName: WHITE_RHINO_VIEWING, label: WHITE_RHINO_VIEWING }];
   const originalGet = ConsoleOperationsClient.getOffDisplayViewingScopeOptions;
   const payloads = [];
   t.after(() => {
      ConsoleOperationsClient.getOffDisplayViewingScopeOptions = originalGet;
   });
   ConsoleOperationsClient.getOffDisplayViewingScopeOptions = async (payload) => {
      payloads.push(payload);
      return { viewingScopes };
   };

   const loaded = await ConsoleOptionsLoader.loadOffDisplayForSeasonViewingScopes({ species, exhibit });

   assert.deepEqual(loaded, viewingScopes);
   assert.deepEqual(payloads, [{ species, exhibit, forSeasonOnly: true }]);
});
