import { JoinedTimesFormatter } from '../shared/joinedTimesFormatter.js';

export class ConsoleStrings {
   static help = {
      continueUntilScheduleEnded: (
         'Leave blank to keep offering with no stop date.'
      ),
      endScheduleToday: (
         'Leave blank to stop offering today. This date is the first day '
         + 'the schedule is not offered.'
      ),
      endUpdateToday: (
         'Leave blank to stop showing the update today. This date is the first '
         + 'day it is not shown.'
      ),
      keepAlertActiveUntilRemoved: (
         'Leave blank to keep the alert active until manually removed (no last day).'
      ),
      keepEventActiveWithoutEndDate: (
         'Leave blank to keep the event active with no last day.'
      ),
      keepClosedUntilManuallyReopened: entityName => (
         `Leave blank to keep the ${entityName} closed until it is manually `
         + 'reopened (no last day).'
      ),
      keepCurrentEndDate: 'Leave blank to keep the current stop date.',
      closureUpdateDates: (
         'The animal stays off display for the dates of this update.'
      ),
      keepOffDisplayUntilOnDisplay: (
         'Leave blank to keep the animal off display until it is manually set '
         + 'back on display (no last day).'
      ),
      keepExplicitlyOpenUntilChanged: (entityName, subject = 'it is') => (
         `Leave blank to keep the ${entityName} explicitly open until ${subject} `
         + 'changed (no last day).'
      ),
      keepRouteUntilChanged: (
         'Leave blank to keep this route until it is changed again (no last day).'
      ),
      keepScheduleUntilChanged: (
         'Leave blank to keep this schedule active with no last day.'
      ),
      endSingleWildEncounterScheduleTime: (
         'Leave blank to stop offering all times for this encounter on the '
         + 'selected date (that date is not offered).'
      ),
      endScheduleTimes: (
         'Select one or more scheduled times to end.'
      ),
      cancelOccurrenceTimes: (
         'Select one or more scheduled times to cancel.'
      ),
      noScheduledEncounterTimes: 'No scheduled times for this encounter.',
      encounterScheduleRows: 'Add each encounter time with the days it runs.',
      talkScheduleRows: 'Add each talk time with the days it runs.',
      removeEncounterScheduleRow: 'Remove this scheduled time',
      removeScheduledTime: time => `Remove ${time}`,
      keepUpdateActiveWithoutEndDate: (
         'Leave blank to keep the update active with no stop date.'
      ),
      keepVisibilityScheduleUntilChanged: (
         'Leave blank to keep this visibility schedule in place with no last day.'
      ),
      startImmediately: 'Leave blank to start immediately.',
      continueUntilReopened: entityName => (
         `Leave blank to keep the ${entityName} closed until reopened (no last day).`
      ),
   };

   static loadErrors = {
      entityOptions: optionsLabel => `Failed to load ${optionsLabel}.`,
      exhibits: 'Failed to load exhibits.',
      locations: 'Failed to load locations.',
      options: 'Failed to load options.',
      attractionHoursTimeBounds: 'Failed to load zoo hours bounds for attraction hours.',
      restrooms: 'Failed to load restrooms.',
      updates: 'Failed to load updates.',
      wildEncounters: 'Failed to load Wild Encounters.',
   };

   static placeholders = {
      attraction: 'Select an attraction',
      date: 'Select a date',
      dailyEndTime: 'Select a daily end time',
      dailyStartTime: 'Select a daily start time',
      weekdayEndTime: 'Select a weekday end time',
      weekdayStartTime: 'Select a weekday start time',
      weekendHolidayEndTime: 'Select a weekend/holiday end time',
      weekendHolidayStartTime: 'Select a weekend/holiday start time',
      endDate: 'Select an end date',
      lastDay: 'Select the last day this applies',
      lastDayOfSchedule: 'Select the last day of this schedule',
      noLongerAppliesOn: 'Select the first day this no longer applies',
      stopsBeingOfferedOn: 'Select the first day this is not offered',
      encounterTimes: 'Select encounter times',
      selectWildEncounterFirst: 'Select a wild encounter first',
      selectDateFirst: 'Select a date first',
      exhibit: 'Select an exhibit',
      giftShop: 'Select a gift shop',
      keepCurrentType: 'Keep current type',
      location: 'Select a location',
      newEndDate: 'Select a new stop date',
      option: 'Select an option',
      restaurant: 'Select a restaurant',
      restroom: 'Select a restroom',
      restroomAlertExample: 'Example: Women\'s restroom is temporarily unavailable',
      scheduledTime: label => `Select ${label} time`,
      speciesSearch: 'Search for a species',
      startDate: 'Select a start date',
      talk: 'Select a talk',
      enclosure: 'Select an enclosure',
      time: 'Select a time',
      type: 'Select a type',
      closureUpdate: 'No closure update',
      update: 'Select an update',
      viewingScope: 'Select viewing scope',
      wildEncounter: 'Select a Wild Encounter',
      transportation: 'Select a transportation',
      transportationStation: 'Select a transportation station',
   };

   static textareas = {
      closedMessage: entityName => `Enter the message shown when the ${entityName} is closed`,
      closureMessage: 'Enter the closure message shown to guests',
      currentDescription: 'Leave blank to keep the current description',
      drinkingFountainsClosedMessage: 'Optional message shown while drinking fountains are closed',
      drinkingFountainsClosedForSeasonReason: 'Enter the reason the drinking fountains are closed for the season',
      eventDescription: 'Enter the event description shown to guests',
      eventLinkExample: 'https://www.torontozoo.com/...',
      eventLocationExample: 'Example: Front Courtyard',
      eventNameExample: 'Example: Conservation Carousel Ride Night',
      offDisplayReason: 'Enter the reason this animal is off display',
      attractionClosedForSeasonReason: 'Enter the reason this attraction is closed for the season',
      restaurantClosedForSeasonReason: 'Enter the reason this restaurant is closed for the season',
      giftShopClosedForSeasonReason: 'Enter the reason this gift shop is closed for the season',
      offDisplayForSeasonReason: 'Enter the reason this animal is off display for the season',
      optionalScheduleMessage: scheduleName => (
         `Enter an optional message for this ${scheduleName} schedule`
      ),
      scheduledClosedMessage: entityName => (
         `Enter the message shown when the ${entityName} is closed outside this schedule`
      ),
      updateDescription: 'Enter the update shown to guests',
      updateTitleExample: 'Example: New baby giraffe',
      viewingAlert: 'Enter the viewing alert shown to guests',
      viewingMessage: 'Enter the viewing message shown to guests',
   };

   static panelTitles = {
      addGuardiansTalkOccurrence: 'Add Meet the Guardians talk occurrence',
      attractionClosed: 'Set attraction as closed',
      attractionClosedForSeason: 'Set attraction as closed for the season',
      attractionOpenForSeason: 'Set attraction as open for the season',
      attractionClosureOverride: 'Create attraction closure override',
      attractionHoursSchedule: 'Set attraction hours',
      attractionOpeningSchedule: 'Set attraction opening schedule',
      cancelGuardiansTalkOccurrence: 'Cancel Meet the Guardians talk occurrence',
      cancelWildEncounterOccurrence: 'Cancel Wild Encounter occurrence',
      createEvent: 'Create event',
      createUpdate: 'Create update',
      drinkingFountainsClosed: 'Close drinking fountains for the season',
      drinkingFountainsOpen: 'Open drinking fountains for the season',
      editUpdate: 'Edit update',
      endGuardiansTalkSchedule: 'End Meet the Guardians talk schedule',
      endUpdate: 'End update',
      endWildEncounterSchedule: 'End Wild Encounter schedule',
      exhibitClosed: 'Set exhibit as closed',
      exhibitClosedForSeason: 'Set exhibit as closed for the season',
      exhibitOpen: 'Set exhibit as open',
      exhibitOpenForSeason: 'Set exhibit as open for the season',
      giftShopClosed: 'Set gift shop as closed',
      giftShopClosedForSeason: 'Set gift shop as closed for the season',
      giftShopOpenForSeason: 'Set gift shop as open for the season',
      giftShopClosureOverride: 'Create gift shop closure override',
      giftShopOpeningSchedule: 'Set gift shop opening schedule',
      guardiansTalkSchedule: 'Set Meet the Guardians talk schedule',
      offDisplay: 'Set animal as off display',
      offDisplayForSeason: 'Set animal as off display for the season',
      onDisplay: 'Set animal as on display',
      onDisplayForSeason: 'Set animal as on display for the season',
      removeRestroomAlert: 'Remove restroom alert',
      removeViewingAlert: 'Remove animal viewing alert',
      removeVisibilitySchedule: 'Remove visibility schedule',
      restaurantClosed: 'Set restaurant as closed',
      restaurantClosedForSeason: 'Set restaurant as closed for the season',
      restaurantOpenForSeason: 'Set restaurant as open for the season',
      restaurantClosureOverride: 'Create restaurant closure override',
      restaurantOpeningSchedule: 'Set restaurant opening schedule',
      restroomAlert: 'Set restroom alert',
      restroomClosed: 'Set restroom as closed',
      restroomOpen: 'Set restroom as open',
      viewingAlert: 'Set animal viewing alert',
      visibilitySchedule: 'Set animal visibility schedule',
      wildEncounterSchedule: 'Set Wild Encounter schedule',
      transportationRoute: 'Set current transportation route',
      transportationStationClosed: 'Set transportation station as closed',
      transportationStationOpen: 'Set transportation station as open',
   };

   static status = {
      animalOffDisplay: result => `${result.species} in ${result.exhibit} was set as off display.`,
      animalOnDisplay: result => `${result.species} in ${result.exhibit} was set as on display.`,
      animalOffDisplayForSeason: result => (
         `${result.species} in ${result.exhibit} was set as off display for the season.`
      ),
      animalOnDisplayForSeason: result => (
         `${result.species} in ${result.exhibit} was set as on display for the season.`
      ),
      closed: name => `${name} was set as closed.`,
      closedForSeason: name => `${name} was set as closed for the season.`,
      closureOverrideSaved: name => `${name} closure override was saved.`,
      drinkingFountainsClosed: 'Drinking fountains were set as closed for the season.',
      drinkingFountainsOpen: 'Drinking fountains were set as open for the season.',
      eventCreated: result => `${result.name} was created.`,
      guardiansTalkScheduleEnded: result => `${result.talk} in ${result.location} schedule was ended.`,
      guardiansTalkScheduleSaved: result => `${result.talk} in ${result.location} schedule was saved.`,
      open: name => `${name} was set as open.`,
      openForSeason: name => `${name} was set as open for the season.`,
      openingScheduleSaved: name => `${name} opening schedule was saved.`,
      attractionHoursScheduleSaved: name => `${name} attraction hours were saved.`,
      explicitlyOpen: name => `${name} was set as explicitly open.`,
      scheduleEnded: name => `${name} schedule was ended.`,
      scheduleSaved: name => `${name} schedule was saved.`,
      scheduleWasEnded: 'Schedule was ended.',
      scheduleWasSaved: 'Schedule was saved.',
      updateCreated: result => `${result.title} was created.`,
      updateEdited: 'Update was edited.',
      updateEnded: 'Update was ended.',
      transportationRouteSet: result => `Transportation route was set to ${result.route}.`,
      animalViewingAlertSaved: result => (
         `${result.species} in ${result.exhibit} was given a viewing alert.`
      ),
      animalViewingAlertRemoved: result => (
         `Viewing alert removed for ${result.species} in ${result.exhibit}.`
      ),
      animalVisibilityScheduleSaved: result => (
         `${result.species} in ${result.exhibit} viewing schedule updated.`
      ),
      animalVisibilityScheduleRemoved: result => (
         `${result.species} in ${result.exhibit} no longer has a visibility schedule.`
      ),
      restroomAlertSaved: result => `${result.restroom} was given an alert.`,
      restroomAlertRemoved: result => `Alert removed for ${result.restroom}.`,
      guardiansTalkOccurrenceAdded: result => (
         `${result.talk} in ${result.location} on ${result.date} at ${result.times[0]} was added.`
      ),
      guardiansTalkOccurrenceCancelled: result => (
         `${result.talk} in ${result.location} on ${result.date} at ${JoinedTimesFormatter.format(result.times)} was cancelled.`
      ),
      wildEncounterOccurrenceCancelled: result => (
         `${result.wildEncounter} on ${result.date} at ${JoinedTimesFormatter.format(result.times)} was cancelled.`
      ),
   };

   static confirm = {
      deleteOldSchedules: 'Delete Old Schedules',
      openingScheduleOverlapMessage: (
         'This schedule overlaps one or more existing schedules. Choose how to resolve the conflict.'
      ),
      openingScheduleOverlapTitle: 'Schedule conflict',
      trimOldSchedules: 'Trim Old Schedules',
   };

   static updateTypes = [
      { value: 'Animal Birth' },
      { value: 'Animal Passing' },
      { value: 'Closure' },
      { value: 'Animal Arrival' },
      { value: 'Animal Departure' },
   ];

   static apiErrors = {
      couldNotSetClosed: 'Could not set "{name}" as closed.',
      couldNotSetOpen: 'Could not set "{name}" as open.',
      couldNotCreateClosureOverride: (
         'Could not create closure override for "{name}".'
      ),
      couldNotSetOpeningSchedule: 'Could not set opening schedule for "{name}".',
      couldNotReplaceOpeningScheduleOverlaps: (
         'Could not replace opening schedule overlaps for "{name}".'
      ),
      couldNotTrimOpeningScheduleOverlaps: (
         'Could not trim opening schedule overlaps for "{name}".'
      ),
      couldNotSetAttractionHours: 'Could not set attraction hours for "{name}".',
      couldNotReplaceAttractionHoursOverlaps: (
         'Could not replace attraction hours overlaps for "{name}".'
      ),
      couldNotTrimAttractionHoursOverlaps: (
         'Could not trim attraction hours overlaps for "{name}".'
      ),
      couldNotSetGuardiansTalkSchedule: (
         'Could not set schedule for "{talk}" at "{location}".'
      ),
      couldNotEndGuardiansTalkSchedule: (
         'Could not end schedule for "{talk}" at "{location}".'
      ),
      couldNotCancelGuardiansTalkOccurrence: (
         'Could not cancel "{talk}" at "{location}" on {date}.'
      ),
      couldNotSetWildEncounterSchedule: 'Could not set schedule for "{name}".',
      couldNotEndWildEncounterSchedule: 'Could not end schedule for "{name}".',
      couldNotCancelWildEncounterOccurrence: 'Could not cancel "{name}" on {date}.',
      couldNotSetRestroomAlert: 'Could not set alert for "{name}".',
      couldNotRemoveRestroomAlert: 'Could not remove alert for "{name}".',
      couldNotSetTransportationRoute: (
         'Could not set transportation route to "{route}".'
      ),
      drinkingFountainsCouldNotSetClosed: (
         'Could not set drinking fountains as closed.'
      ),
      drinkingFountainsCouldNotSetOpen: 'Could not set drinking fountains as open.',
      couldNotCreateUpdate: 'Could not create update.',
      couldNotEndUpdate: 'Could not end update.',
      couldNotEditUpdate: 'Could not edit update.',
      couldNotCreateEvent: 'Could not create event.',
      noAnimalFoundWithSpecies: 'No animal found with species "{species}".',
      noOffDisplayEntryFound: (
         'No off display entry found for "{species}" in "{exhibit}".'
      ),
      couldNotSetLimitedViewingSchedule: (
         'Could not set limited viewing schedule for "{species}" in "{exhibit}".'
      ),
      couldNotRemoveVisibilitySchedule: (
         'Could not remove visibility schedule for "{species}" in "{exhibit}".'
      ),
      couldNotSetViewingAlert: (
         'Could not set viewing alert for "{species}" in "{exhibit}".'
      ),
      couldNotRemoveViewingAlert: (
         'Could not remove viewing alert for "{species}" in "{exhibit}".'
      ),
      couldNotClearItinerary: 'Could not clear itinerary.',
      couldNotAcceptItineraryChanges: 'Could not accept itinerary changes.',
      invalidAttractionHours: (
         'Attraction hours must fall within regular zoo hours for the selected date range.'
      ),
      guardiansTalkOccurrenceAlreadyExists: (
         '"{talk}" at "{location}" on {date} at {talkTime} already exists.'
      ),
      couldNotAddGuardiansTalkOccurrence: (
         'Could not add "{talk}" at "{location}" on {date}.'
      ),
      couldNotResolveAttractionHoursTimeBounds: (
         'Could not resolve zoo hours bounds for attraction hours.'
      ),
   };

   static validation = {
      dateRangeInvalid: 'Invalid start or end date.',
      dailyViewingTimes: 'Daily viewing start and end times are required.',
      duplicateEncounterTime: 'Each encounter time can only be added once.',
      encounterScheduleRowNeedsDay: 'Each scheduled time needs at least one day selected.',
      endDateBeforeStartDate: 'End date cannot be before the start date.',
      entityRequired: entityLabel => `${entityLabel} is required.`,
      oneDay: 'At least one day must be selected.',
      oneChange: 'Enter at least one change.',
      weeklyAvailability: 'At least one day or holidays must be selected.',
      attractionHoursTimesRequired: (
         'Weekday and weekend/holiday start and end times are required.'
      ),
      attractionHoursWeekdayOrder: (
         'Weekday start time must be before weekday end time.'
      ),
      attractionHoursWeekendHolidayOrder: (
         'Weekend/holiday start time must be before weekend/holiday end time.'
      ),
      attractionHoursWeekdayBounds: (
         'Weekday hours must fall within regular zoo hours.'
      ),
      attractionHoursWeekendHolidayBounds: (
         'Weekend/holiday hours must fall within regular zoo hours.'
      ),
   };
}
