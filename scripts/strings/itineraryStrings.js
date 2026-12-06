import { CommonStrings } from './commonStrings.js';

export class ItineraryStrings {
   static itinerary = {
      actions: {
         accept: 'Accept',
         add: 'Add',
         addSymbol: '+',
         adjust: 'Adjust',
         build: 'Build Itinerary',
         cancel: 'Cancel',
         clear: 'Clear',
         confirm: 'Confirm',
         edit: 'Edit',
         editItinerary: 'Edit Itinerary',
         finish: 'Finish',
         next: 'Next',
         ok: 'OK',
         previous: 'Previous',
         remove: '−',
         discard: 'Discard',
      },
      aria: {
         addToItinerary: 'Add {name} to itinerary',
         addToItineraryWithScheduleOverride: (
            'Add {name} to itinerary with adjusted talk time'
         ),
         closeBuilder: 'Close itinerary builder',
         panel: 'Itinerary panel',
         removeFromItinerary: 'Remove {name} from itinerary',
         removeFromItineraryWithScheduleOverride: (
            'Remove {name} from itinerary with adjusted talk time'
         ),
         selectRegionsAndExhibits: 'Select regions and exhibits',
      },
      map: {
         plannedViaTransportation: transportationName => (
            `This animal is only planned via the ${transportationName} on your itinerary.`
         ),
      },
      settings: {
         title: 'Settings',
         heading: 'Itinerary warnings',
         subtitle: 'Choose which itinerary warnings to show.',
         openAriaLabel: 'Itinerary settings',
         closeAriaLabel: 'Close settings',
         saveChangesMessage: (
            'You have unsaved settings changes. Would you like to save them before closing?'
         ),
      },
      confirmation: {
         attractionMayBeClosed: 'Attraction May Be Closed',
         attractionAlsoTransportationTitle: 'Add as Attraction?',
         attractionAlsoTransportationMessage: attractionName => (
            `The ${attractionName} can be added as a transportation method to reduce walking, or as an attraction for a scenic trip around the zoo. This action will add the ${attractionName} as an attraction.`
         ),
         closedAttractionMessage: attractionName => (
            `The ${attractionName} is closed on your visit date. Do you still want to add it to your itinerary?`
         ),
         closedAttractionFallbackName: 'This attraction',
         animalFallbackName: 'This animal',
         animalOffDisplayUnknownLikelihoodMessage: species => (
            `The ${species} may be off display on your visit date. Do you still want to add it to your itinerary?`
         ),
         animalOffDisplayLowLikelihoodMessage: (species, threshold, likelihood) => (
            `The ${species} has a viewing likelihood below ${threshold}% (${likelihood}) for your visit date and may be off display. Do you still want to add it to your itinerary?`
         ),
         addAsTransportationTitle: 'Add as Transportation?',
         addAsTransportationMessage: transportationName => (
            `The ${transportationName} will be used to reduce walking distance when bulk scheduling. This action will add the ${transportationName} as a transportation method.`
         ),
         clearMessage: (
            'This will remove all selected Animals, Attractions, Meet the Guardians talks, and Wild Encounters.'
         ),
         clearTitle: 'Clear Itinerary?',
         saveChangesMessage: (
            'You have unsaved itinerary changes. Would you like to save them before closing?'
         ),
         saveChangesTitle: 'Save Changes?',
         saveIssuesButton: 'Proceed',
         proceedAnyway: 'Proceed Anyway',
         saveIssuesTitle: 'Your Itinerary Has the Following Issues:',
         buildWarningScheduleOverlapTitle: 'Schedule overlap',
         buildWarningWithoutAnimalTitle: 'No matching animal',
         buildWarningLongWaitTitle: 'Long wait',
         buildWarningScheduleOverlapMessage: (talkName, talkTime) => (
            `The ${talkName} guardians talk at ${talkTime} overlaps scheduled items. Those items will be rescheduled around it.`
         ),
         buildWarningScheduleOverlapMessageWithoutTime: talkName => (
            `The ${talkName} guardians talk overlaps scheduled items. Those items will be rescheduled around it.`
         ),
         buildWarningWildEncounterOverlapMessage: (encounterName, encounterTime) => (
            `The ${encounterName} wild encounter at ${encounterTime} overlaps scheduled items. Those items will be rescheduled around it.`
         ),
         buildWarningWildEncounterOverlapMessageWithoutTime: encounterName => (
            `The ${encounterName} wild encounter overlaps scheduled items. Those items will be rescheduled around it.`
         ),
         buildWarningWithoutAnimalMessage: (talkName, talkTime) => (
            `The ${talkName} guardians talk at ${talkTime} does not match an animal on your itinerary.`
         ),
         buildWarningWithoutAnimalMessageWithoutTime: talkName => (
            `The ${talkName} guardians talk does not match an animal on your itinerary.`
         ),
         buildWarningLongWaitMessage: (activityName, activityTime, type) => (
            `The ${activityName} ${type} at ${activityTime} is a long wait from your other scheduled items.`
         ),
         buildWarningLongWaitMessageWithoutTime: (activityName, type) => (
            `The ${activityName} ${type} is a long wait from your other scheduled items.`
         ),
         proceedWithoutConflictSelectionMessage: (
            'None of these conflicting activities will be added to your itinerary.'
         ),
         proceedWithoutConflictSelectionTitle: (
            'Proceed Without Selecting an Activity?'
         ),
         proceedWithUnresolvedConflictsMessage: (
            'You have not made a selection for every conflict. Only the activities you selected will be added to your itinerary.'
         ),
         proceedWithUnresolvedConflictsTitle: (
            'Proceed Without Resolving All Conflicts?'
         ),
         proceedWithAdditionalSelectableActivitiesMessage: (
            'You can still add more conflicting activities that do not overlap with your current selections.'
         ),
         proceedWithAdditionalSelectableActivitiesTitle: (
            'Add More Activities?'
         ),
         closeSaveIssuesTitle: 'Close Without Adding an Activity?',
         scheduleConflictsMessage: (
            'Select the activities you want. You can add more than one as long as their times do not overlap.'
         ),
         scheduleConflictsTitle: 'Schedule Conflicts',
         scheduleOverrideSelectionMessage: (
            'These selections overlap in time. We’ll fit them into your day by shortening some activities, with Wild Encounters taking priority.'
         ),
         scheduleOverrideSelectionTitle: 'Adjust Activity Times?',
         visitWindowOverflowTitle: 'Scheduled Items Outside Visit Hours',
         visitWindowOverflowMessage: (
            'Kept items stay on your itinerary, and visit hours expand to cover them. Dropped items are removed.'
         ),
         visitWindowOverflowArrivalEnd: 'Starts before arrival',
         visitWindowOverflowDepartureEnd: 'Ends after departure',
         visitWindowOverflowBothEnds: 'Starts before arrival and ends after departure',
         shortVisitTitle: 'Short Visit?',
         shortVisitMessage: (
            'Your arrival and departure times are very close together. Are you sure you want to save these times?'
         ),
         earlyAdmissionTitle: 'Early Admission Hours',
         earlyAdmissionMessage: (
            'Early admission hours are only available for members and sensory hours. '
         ),
         doNotShowAgain: 'Don’t show this again',
         scheduleItemNotOnItineraryTitle: 'Add to Itinerary?',
         scheduleItemNotOnItineraryMessage: (
            'This item is not on your itinerary yet. Do you want to add it and schedule a time?'
         ),
         scheduleItemNotOnItineraryConfirm: 'Add to Schedule',
         attractionOutsideOperatingHoursTitle: 'Outside Attraction Hours',
         attractionOutsideOperatingHoursMessage: (
            'The selected time is outside this attraction’s operating hours. '
            + 'Adjust to the closest available time within those hours?'
         ),
         guardiansTalkRescheduleTitle: 'Add Guardians Talk?',
         guardiansTalkRescheduleMessage: (talkName, talkTime) => (
            `Adding the ${talkName} guardians talk will put it at ${talkTime} on your day and update your walking route. Your items will be rescheduled around it.`
         ),
         guardiansTalkRescheduleMessageWithoutTime: talkName => (
            `Adding the ${talkName} guardians talk will add it to your day and update your walking route. Your items will be rescheduled around it.`
         ),
         fixedTimeItemLongWaitTitle: type => (
            `Long Wait for ${type}?`
         ),
         fixedTimeItemLongWaitMessage: (itemName, itemTime, type) => (
            `The ${itemName} ${type} at ${itemTime} is a long wait from your other scheduled items. Do you still want to keep it on your plan?`
         ),
         fixedTimeItemLongWaitMessageWithoutTime: (itemName, type) => (
            `The ${itemName} ${type} is a long wait from your other scheduled items. Do you still want to keep it on your plan?`
         ),
         guardiansTalkWithoutAnimalTitle: 'Guardians Talk Without Matching Animal?',
         guardiansTalkWithoutAnimalMessage: (talkName, talkTime) => (
            `The ${talkName} guardians talk at ${talkTime} does not match an animal on your itinerary. Do you still want to keep it on your plan?`
         ),
         guardiansTalkWithoutAnimalMessageWithoutTime: talkName => (
            `The ${talkName} guardians talk does not match an animal on your itinerary. Do you still want to keep it on your plan?`
         ),
         attractionWithoutAnimalTitle: 'Attraction Without Matching Animal?',
         attractionWithoutAnimalBody: (attractionName, attractionTime) => (
            `The ${attractionName} attraction at ${attractionTime} does not match an animal on your itinerary.`
         ),
         attractionWithoutAnimalBodyWithoutTime: attractionName => (
            `The ${attractionName} attraction does not match an animal on your itinerary.`
         ),
         attractionWithoutAnimalConfirmPrompt: (
            ' Do you still want to keep it on your plan?'
         ),
         updatePlanConfirm: 'Update Plan',
         wildEncounterRescheduleTitle: 'Add Wild Encounter?',
         wildEncounterRescheduleMessage: (encounterName, encounterTime) => (
            `Adding the ${encounterName} wild encounter will put it at ${encounterTime} on your day and update your walking route. Your items will be rescheduled around it.`
         ),
         wildEncounterRescheduleMessageWithoutTime: encounterName => (
            `Adding the ${encounterName} wild encounter will add it to your day and update your walking route. Your items will be rescheduled around it.`
         ),
         removeItemTitle: 'Remove from Itinerary?',
         removeItemMessage: (
            'It will no longer appear in your day plan or itinerary lists. You can add it again later from the itinerary builder.'
         ),
         removeTransitTransportationMessage: (
            'It will no longer appear in your day plan or itinerary lists. Your remaining items will be rescheduled without it. You can add it again later from the itinerary builder.'
         ),
         animalMayBeOffDisplay: 'Animal May Be Off Display',
         bulkScheduleItineraryNotEnoughTimeMessage: 'There is not enough time left in your day to schedule all unscheduled animals. Some animals could not be added to your day plan, but they are still on your itinerary.',
      },
      emptyText: {
         animals: 'No animals found.',
         attractions: 'No attractions found.',
         guardiansTalks: 'No Meet the Guardians talks found for this day',
         regions: 'No regions available right now.',
         results: 'No results found.',
         transportations: 'No transportation options found.',
         wildEncounters: 'No wild encounters found for this day',
      },
      emptyPanel: 'Build an itinerary to see it here.',
      panel: {
         editSectionAria: title => `Edit ${title}`,
         nameButtonInfo: '{name}, info',
         nameButtonSpeciesInfo: '{name}, species info',
         toggleSectionAria: title => `Toggle ${title}`,
      },
      stale: {
         title: 'Itinerary Date Has Passed',
         message: (
            'Your saved itinerary is scheduled for a day which has passed. Choose a new date to keep your plan, or clear it to start over.'
         ),
         recover: 'Choose New Date',
         recoveryTitle: 'Choose a New Visit Date',
         recoverySubtitle: (
            'Pick a future visit date for your saved itinerary. We will check what still works on that day.'
         ),
      },
      errors: {
         generic: 'Could not update itinerary.',
         itineraryDateNotSet: 'Set a visit date before saving your itinerary.',
         saveFailed: 'Could not save itinerary.',
         timeOrderInvalid: 'Arrival time must be before departure.',
         arrivalDepartureTooClose: 'Could not update itinerary time.',
         earlyAdmissionRequiresMembership: 'Early admission requires membership.',
         noAvailableSlot: 'No open time slot is available for this item.',
         requestedTimeNotAvailable: (
            'That time is not available. Select another start time and try again.'
         ),
         attractionOutsideOperatingHours: (
            'The selected time is outside this attraction’s operating hours.'
         ),
         itemNotOnItinerary: 'This item must be on your itinerary before it can be scheduled.',
         itemAlreadyScheduled: 'This item is already scheduled.',
         timeOutOfBounds: 'One or more visit times are outside operating hours for this date.',
         activityNotOnDaySchedule: (
            'That talk or encounter is not scheduled on your visit day.'
         ),
         scheduleWindowUnavailable: (
            'Operating hours are unavailable for this visit date.'
         ),
         bulkScheduleItineraryAlreadyScheduled: (
            'There were no items to schedule.'
         ),
         unscheduleAllNothingScheduled: 'There were no items to unschedule.',
      },
      dayPlanner: {
         aria: 'Itinerary day planner preview',
         arrivalInputLabel: 'Arrival time',
         clearArrivalTimeAria: 'Clear arrival time',
         arrivalTimeInvalid: (
            'Arrival time must be between opening and last admission.'
         ),
         arrivalLabel: 'Arrival',
         arrivalTimeMenuAria: 'Arrival time options',
         remove: 'Remove',
         unschedule: 'Unschedule',
         scheduledItemMenuAria: 'Scheduled item options for {name}',
         dayPlannerLabel: 'Day Planner View',
         date: 'Saturday, June 20',
         departureInputLabel: 'Departure time',
         clearDepartureTimeAria: 'Clear departure time',
         departureTimeMenuAria: 'Departure time options',
         departureTimeInvalid: (
            'Departure time must be between opening and closing.'
         ),
         departureTimeAfterArrivalInvalid: (
            'Departure time must be after arrival.'
         ),
         earlyAdmissionLabel: 'Early Admission',
         firstSlot: '9:30 AM',
         listViewLabel: 'List View',
         closeLabel: 'Zoo Closes',
         hoursUnavailable: 'Zoo hours are unavailable for this date.',
         lastAdmissionLabel: 'Last Admission',
         openLabel: 'Zoo Opens',
         secondSlot: '10:00 AM',
         thirdSlot: '10:30 AM',
         title: 'Day Plan',
         scheduledTitle: 'Scheduled Items',
         unscheduledTitle: 'Unscheduled Items',
         scheduleItemButton: 'Schedule an item',
         rebuildScheduleButton: 'Rebuild schedule',
         rebuildScheduleButtonBusy: 'Rebuilding…',
         rebuildScheduleSuccess: 'Schedule rebuilt',
         unscheduleAllButton: 'Unschedule all items',
         unscheduleAllButtonBusy: 'Unscheduling…',
         unscheduleAllSuccess: 'All items unscheduled',
         previousScheduledItem: 'Previous scheduled item',
         nextScheduledItem: 'Next scheduled item',
         scheduledPillMoreCount: count => CommonStrings.format.moreCount(count),
         scheduledPillGroupLabel: (firstLabel, extraCount) => (
            `${firstLabel} + ${extraCount}`
         ),
      },
      scheduleItem: {
         title: 'Schedule item',
         errorTitle: 'Unable to Schedule',
         scheduleButton: 'Schedule',
         typeLabel: 'Item type',
         typePlaceholder: 'Choose what to schedule',
         searchLabel: 'Search',
         searchPlaceholder: 'Search your itinerary items',
         onlyItineraryItemsLabel: 'Only show items on my itinerary',
         timeLabel: 'Schedule time',
         timePlaceholder: '--:-- --',
         durationLabel: 'Duration',
         durationPlaceholder: 'Minutes (optional)',
         emptyResults: 'No matching items found.',
         selectItem: 'Select {name}',
         itemSelected: 'Selected {name}',
         schedulingBusy: 'Scheduling…',
      },
      itemImage: title => `${title} image`,
      itemPhoto: title => `${title} photo`,
      removedItems: {
         animalsAddedSubtitle: (
            'The following animals from your selected exhibits are available on your new date and were added to your itinerary.'
         ),
         animalsAddedTitle: 'Animals Added',
         animalsRemovedSubtitle: (
            'The following animals are unavailable on your new date for the reasons listed below.'
         ),
         animalsRemovedTitle: 'Removed Animals',
         attractionsRemovedTitle: 'Removed Attractions',
         attractionsSubtitle: 'The following attractions are unavailable on your new date.',
         // TO-DO: This string should be updated. It is not that the animals are easier to see, but rather that are more
         // likely to be on display.
         improvedAnimalVisibilitySubtitle: (
            'The following animals remain on your itinerary and are expected to be easier to see on your new date.'
         ),
         improvedAnimalVisibilityTitle: 'Improved Animal Visibility',
         itineraryUpdated: 'Itinerary Updated',
         itineraryTimesSubtitle: 'The following times were adjusted for your new date.',
         itineraryTimesTitle: 'Times Updated',
         unscheduledSubtitle: (
            'These items are still on your itinerary, but their scheduled times are not available on the new date.'
         ),
         unavailableReason: reason => `Unavailable: ${reason}`,
         notAvailableOnDate: reason => `Not available on this date: ${reason}`,
         projectedVisibilityChanged: (before, after) => (
            `Projected visibility changed from ${before} to ${after} on your new date.`
         ),
         arrivalAdjusted: (oldTime, newTime) => (
            `Arrival changed from ${oldTime} to ${newTime} because the new date has different admission hours.`
         ),
         departureAdjusted: (oldTime, newTime) => (
            `Departure changed from ${oldTime} to ${newTime} because the new date has different operating hours.`
         ),
         emptyItinerarySubtitle: (
            'None of your selected items are available on the new date. You can view alternatives below.'
         ),
         reducedAnimalVisibilitySubtitle: (
            'The following animals remain on your itinerary, but are expected to be less visible on your new date.'
         ),
         reducedAnimalVisibilityTitle: 'Reduced Animal Visibility',
         someDetailsChanged: 'Some itinerary details changed',
         talksRemovedTitle: 'Removed Meet The Guardians',
         talksSubtitle: 'The following talks are not scheduled on your new date.',
         changedSubtitle: 'Some itinerary details changed for your new date. Review the updates below.',
         viewAlternatives: 'View Alternatives',
         wildEncountersRemovedTitle: 'Removed Wild Encounters',
         wildEncountersSubtitle: 'The following encounters are not available on your new date.',
         emptyItineraryTitle: 'Your itinerary is now empty',
         keepInItinerary: 'Keep',
         removeFromItineraryHint: 'This item will stay on your itinerary when you accept.',
      },
      searchPlaceholder: 'Search...',
      selectors: {
         animalButtonName: '{title}, {exhibit}',
         animalSubtitle: 'Search and add animals to your plan.',
         attractionSubtitle: 'Search and add attractions to your plan.',
         builderTitle: 'Itinerary Builder',
         defaultTitle: 'Add Items',
         defaultSubtitle: 'Search and add items to your plan.',
         guardiansTalkSubtitle: 'Search and add talks to your plan.',
         includeOffDisplayAnimals: 'Include off-display animals',
         lowVisibilityHint: 'Very low chance of seeing this animal',
         titleAnimals: 'Add Animals',
         titleAttractions: 'Add Attractions',
         titleDate: 'Set Visit Date',
         titleRegions: 'Add Animals by Region',
         titleTransportations: 'Add Transportation',
         talkFallback: 'Talk',
         meetingSpot: 'Meeting Spot',
         visitDate: 'Visit Date',
         visitDateSubtitle: 'Choose the date for your visit.',
         transportationSubtitle: 'Search and add transportation to your plan.',
         wildEncounterSubtitle: 'Search and add wild encounters to your plan.',
      },
   };
}
