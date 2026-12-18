import { ConsoleOperationsClient } from '../../api/consoleOperationsClient.js';
import { ConsoleOptionsLoaderHelper } from './consoleOptionsLoaderHelper.js';
import { ScheduleItemKind } from '../../shared/enums/scheduleItemKind.js';

export class ConsoleOptionsLoader {
   static async loadSpecies() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'species',
         fetchOptions: ConsoleOperationsClient.getSpeciesOptions,
         resultKey: 'species',
      });
   }

   static async loadExhibits() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'exhibits',
         fetchOptions: ConsoleOperationsClient.getExhibitOptions,
         resultKey: 'exhibits',
      });
   }

   static async loadExhibitsForSpecies(species) {
      const result = await ConsoleOperationsClient.getExhibitsForSpecies({ species });
      return result.exhibits;
   }

   static async loadClosedExhibits() {
      const result = await ConsoleOperationsClient.getClosedExhibitOptions({});
      return result.exhibits;
   }

   static async loadClosedForSeasonExhibits() {
      const result = await ConsoleOperationsClient.getClosedExhibitOptions({ forSeasonOnly: true });
      return result.exhibits;
   }

   static async loadOffDisplayExhibits(species) {
      const result = await ConsoleOperationsClient.getOffDisplayExhibitOptions(
         species ? { species } : {}
      );
      return result.exhibits;
   }

   static async loadOffDisplayViewingScopes({ species, exhibit } = {}) {
      const result = await ConsoleOperationsClient.getOffDisplayViewingScopeOptions({
         species,
         exhibit,
      });
      return result.viewingScopes;
   }

   static async loadOffDisplayForSeasonExhibits(species) {
      const result = await ConsoleOperationsClient.getOffDisplayExhibitOptions({
         species,
         forSeasonOnly: true,
      });
      return result.exhibits;
   }

   static async loadOffDisplayForSeasonViewingScopes({ species, exhibit }) {
      const result = await ConsoleOperationsClient.getOffDisplayViewingScopeOptions({
         species,
         exhibit,
         forSeasonOnly: true,
      });
      return result.viewingScopes;
   }

   static async loadVisibilityScheduleExhibits(species) {
      const result = await ConsoleOperationsClient.getAnimalVisibilityScheduleExhibitOptions(
         species ? { species } : {}
      );
      return result.exhibits;
   }

   static async loadViewingAlertExhibits(species) {
      const result = await ConsoleOperationsClient.getAnimalViewingAlertExhibitOptions(
         species ? { species } : {}
      );
      return result.exhibits;
   }

   static async loadRestaurants() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'restaurants',
         fetchOptions: ConsoleOperationsClient.getRestaurantNameOptions,
         resultKey: 'restaurants',
      });
   }

   static async loadClosedForSeasonRestaurants() {
      const result = await ConsoleOperationsClient.getClosedForSeasonRestaurantNames();
      return result.restaurants;
   }

   static async loadRestrooms() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'restrooms',
         fetchOptions: ConsoleOperationsClient.getRestroomNameOptions,
         resultKey: 'restrooms',
      });
   }

   static async loadClosedRestrooms() {
      const result = await ConsoleOperationsClient.getClosedRestroomOptions();
      return result.restrooms;
   }

   static async loadAlertRestrooms() {
      const result = await ConsoleOperationsClient.getRestroomAlertOptions();
      return result.restrooms;
   }

   static async loadGiftShops() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'giftShops',
         fetchOptions: ConsoleOperationsClient.getGiftShopNameOptions,
         resultKey: 'gift_shops',
      });
   }

   static async loadClosedForSeasonGiftShops() {
      const result = await ConsoleOperationsClient.getClosedForSeasonGiftShopNames();
      return result.gift_shops;
   }

   static async loadClosedForSeasonAttractions() {
      const result = await ConsoleOperationsClient.getClosedForSeasonAttractionNames();
      return result.attractions;
   }

   static async loadAttractions() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'attractions',
         fetchOptions: ConsoleOperationsClient.getAttractionNameOptions,
         resultKey: ScheduleItemKind.ATTRACTION.itemType,
      });
   }

   static async loadTransportations() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'transportations',
         fetchOptions: ConsoleOperationsClient.getTransportationNameOptions,
         resultKey: 'transportations',
      });
   }

   static async loadTransportationStations(transportation) {
      const payload = {};

      if (transportation) {
         payload.transportation = transportation;
      }

      const result = await ConsoleOperationsClient.getTransportationStationNameOptions(payload);
      return result.transportation_stations;
   }

   static async loadClosedTransportationStations(transportation) {
      const payload = {};

      if (transportation) {
         payload.transportation = transportation;
      }

      const result = await ConsoleOperationsClient.getClosedTransportationStationOptions(payload);
      return result.transportation_stations;
   }

   static async loadWildEncounters() {
      return ConsoleOptionsLoaderHelper.loadCachedOptions({
         cacheKey: 'wildEncounters',
         fetchOptions: ConsoleOperationsClient.getWildEncounterNameOptions,
         resultKey: ScheduleItemKind.WILD_ENCOUNTER.itemType,
      });
   }

   static async loadScheduledWildEncounters() {
      const result = await ConsoleOperationsClient.getWildEncounterScheduleOptions();
      return result.wild_encounters;
   }
}
