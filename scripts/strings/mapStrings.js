import { ValueNormalizer } from '../api/valueNormalizer.js';

export class MapStrings {
   static map = {
      exploreMenuAria: 'Explore menu',
      exploreTitle: 'Explore',
      filterLabel: 'Filter:',
      filterTypes: {
         defibrillator: 'Defibrillators',
         drinkingFountain: 'Drinking Fountains',
         emergencyIntercom: 'Emergency Intercoms',
         eventSite: 'Event Sites',
         giftShop: 'Gift Shops',
         guestService: 'Guest Services',
         guardiansTalk: 'Meet The Guardians Talks',
         pavilion: 'Pavilions',
         picnicSite: 'Picnic Sites',
         restaurant: 'Restaurants',
         restroom: 'Restrooms',
      },
      toggleLabels: {
         includeClosedAttractions: 'Include closed attractions',
         includeClosedGiftShops: 'Include closed gift shops',
         includeClosedRestaurants: 'Include closed restaurants',
         includeClosedRestrooms: 'Include closed restrooms',
         showMapLabels: 'Show region/pavilion text',
      },
      mapAria: 'Toronto Zoo Map',
      viewControls: {
         label: 'Map view controls',
         keyboardHint: 'Use Left and Right Arrow to move between buttons.',
         zoomIn: 'Zoom in',
         zoomOut: 'Zoom out',
         reset: 'Reset map view',
         resetText: 'Reset',
         left: 'Pan map left',
         up: 'Pan map up',
         down: 'Pan map down',
         right: 'Pan map right',
      },
      markerKeyboardHint: 'Arrow keys move between markers. Enter or Space opens a marker.',
      markerAria: 'Map marker',
      markerAriaGroup: (count, noun, name, moreCount) => (
         `${count} ${noun}: ${name} and ${moreCount} more`
      ),
      markerAriaNouns: {
         animal: 'species',
         pavilion: 'pavilions',
         transportationStation: 'stations',
         guardiansTalk: 'talks',
         wildEncounter: 'wild encounters',
         drinkingFountain: 'drinking fountains',
         defibrillator: 'defibrillators',
         emergencyIntercom: 'emergency intercoms',
         guestService: 'guest services',
         picnicSite: 'picnic sites',
         eventSite: 'event sites',
      },
      visitDateAndHours: (dateLabel, hoursLabel) => `${dateLabel} \u00B7 ${hoursLabel}`,
      hoursUnavailable: 'Hours unavailable',
      mapPresetPlaceholder: 'Select a map',
      mapPresetLabel: 'Map preset',
      mapPresets: {
         summer: 'Summer Map',
         winter: 'Winter Map',
         specificDay: 'Specific Date',
      },
      presetIds: {
         summer: 'summer',
         winter: 'winter',
         specificDay: 'specific-day',
      },
      pinKey: {
         less: 'Less likely on display',
         more: 'More likely on display',
         offDisplayForSeason: 'Off display for the season',
      },
      searchLabel: 'Search map',
      events: {
         title: 'Events',
      },
      updates: {
         title: 'Updates',
      },
      loadSvgFailed: status => `Failed to load zoo map SVG: ${status}`,
      filter: {
         attractions: 'Attractions',
      },
      hover: {
         defibrillator: 'Defibrillator',
         drinkingFountain: 'Drinking Fountain',
         emergencyIntercom: 'Emergency Intercom',
         eventSite: 'Event Site',
         guestService: 'Guest Service',
         guardiansTalkWithName: name => `${name} Meet The Guardians Talk`,
         picnicSite: 'Picnic Site',
         wildEncounterMeetingSpot: 'Wild Encounter Meeting Spot',
         wildEncounterMeetingSpotWithName: name => `Wild Encounter • ${name} - Meeting Spot`,
         wildEncounterMultiple: (name, count) => (
            `Wild Encounter • ${name} + ${count} more - Meeting Spot`
         ),
      },
      visibleViaTransportation: transportationName => (
         `This animal is only visible via the ${transportationName}.`
      ),
      hideExploreMenu: 'Hide Explore menu',
      hideUpdates: 'Hide updates and events',
      itemPosition: (current, total) => `${current} of ${total}`,
      nextEvent: 'Next event',
      nextUpdate: 'Next update',
      previousEvent: 'Previous event',
      previousUpdate: 'Previous update',
      showExploreMenu: 'Show Explore menu',
      showUpdates: 'Show updates and events',
      updatesAndEvents: 'Updates and events',
      transportationRoute: {
         none: 'None',
         current: 'Current Route',
         title: name => `${name} route`,
         route: route => {
            const normalized = ValueNormalizer.asTrimmedString(route);

            if (!normalized) {
               return '';
            }

            return `${normalized.charAt(0).toUpperCase()}${normalized.slice(1)} Route`;
         },
      },
   };

   static search = {
      extraCharge: 'Extra Charge',
      freeWithAdmission: 'Free With Admission',
      location: location => `Location: ${location}`,
      region: region => `Region: ${region}`,
   };

   static tooltips = {
      defaultTransportationStationName: 'Zoomobile Station',
      description: value => `Description: ${value}`,
      guardiansTalkDescription: (
         'Join our knowledgeable Guardians as they share fascinating facts about our animal residents. Discover how they are cared for, learn about conservation efforts, and explore the important role enrichment plays in their well-being. You may also see the animals enjoying their meals, learn about their diets, and observe their natural behaviours in action. Follow the schedule below to learn more about your favourite Toronto Zoo animals!'
      ),
      likelihoodDetail: (phrase, percentLabel) => `On display: ${phrase} (${percentLabel})`,
      seasonalSchedule: value => `Seasonal Schedule: ${value}`,
      startTime: value => `Start Time: ${value}`,
      times: value => `Times: ${value}`,
      menu: 'MENU',
      detailsAria: label => `${label} details`,
      detailsWithNoticeAria: (label, notice) => `${label} details. ${notice}`,
      closeDetailsAria: 'Close details',
      previousCardAria: 'Previous item',
      nextCardAria: 'Next item',
   };
}
