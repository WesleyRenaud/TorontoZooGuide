import { ItineraryTimeView } from '../panel/components/itineraryTimeView.js';
import { DayPlannerScheduleController } from '../panel/dayPlannerScheduleController.js';
import { Strings } from '../../strings.js';
import { ValidationBubbleFragment } from '../../validationBubbleFragment.js';

export class DateSelectorTimeFields {
   static ARRIVAL_INPUT_INDEX = 0;
   static DEPARTURE_INPUT_INDEX = 1;
   static INPUT_WRAP_SELECTOR = '.itinerary-day-time-input-wrap';

   static buildTimePickerOptions(bounds) {
      if (!bounds?.minClockTime || !bounds?.maxClockTime) {
         return {};
      }

      return {
         minTime: bounds.minClockTime,
         maxTime: bounds.maxClockTime,
      };
   }

   static visitTimeValidationStrings(strings = Strings) {
      return {
         ...strings.itinerary.dayPlanner,
         timeOrderInvalid: strings.itinerary.errors.timeOrderInvalid,
      };
   }

   static resolveVisitTimesValidationIssue(
      arrivalTime,
      departureTime,
      zooHours,
      itinerary = {},
      strings = DateSelectorTimeFields.visitTimeValidationStrings()
   ) {
      if (!zooHours) {
         return null;
      }

      const arrivalBounds = DayPlannerScheduleController.buildArrivalTimeBounds(zooHours, itinerary);
      const departureBounds = DayPlannerScheduleController.buildDepartureTimeBounds(zooHours);

      const arrivalError = DayPlannerScheduleController.resolveArrivalTimeValidationError(
         arrivalTime,
         arrivalBounds,
         departureTime,
         strings
      );
      if (arrivalError) {
         return {
            message: arrivalError,
            inputIndex: DateSelectorTimeFields.ARRIVAL_INPUT_INDEX,
         };
      }

      const departureError = DayPlannerScheduleController.resolveDepartureTimeValidationError(
         departureTime,
         departureBounds,
         arrivalTime,
         strings
      );
      if (departureError) {
         return {
            message: departureError,
            inputIndex: DateSelectorTimeFields.DEPARTURE_INPUT_INDEX,
         };
      }

      return null;
   }

   static showVisitTimesValidationIssue(
      containerEl,
      issue,
      createBubble = ValidationBubbleFragment.createValidationBubbleController
   ) {
      const anchorEl = containerEl.querySelectorAll(DateSelectorTimeFields.INPUT_WRAP_SELECTOR)[
         issue.inputIndex
      ];
      const bubble = createBubble({ anchorEl });

      bubble.show(issue.message);

      return bubble;
   }

   static mount({
      containerEl,
      arrivalTime = null,
      departureTime = null,
      zooHours = null,
      itinerary = {},
      strings = Strings,
      makeTimeInput = ItineraryTimeView.makeItineraryTimeInput,
      onArrivalTimeChange = null,
      onDepartureTimeChange = null,
      getArrivalTime = () => arrivalTime,
      getDepartureTime = () => departureTime,
   } = {}) {
      if (!containerEl) {
         return;
      }

      const dayPlannerStrings = DateSelectorTimeFields.visitTimeValidationStrings(strings);
      const arrivalBounds = zooHours
         ? DayPlannerScheduleController.buildArrivalTimeBounds(zooHours, itinerary)
         : null;
      const departureBounds = zooHours
         ? DayPlannerScheduleController.buildDepartureTimeBounds(zooHours)
         : null;

      containerEl.replaceChildren(
         makeTimeInput({
            label: dayPlannerStrings.arrivalInputLabel,
            value: arrivalTime,
            onChange: onArrivalTimeChange,
            clearAriaLabel: dayPlannerStrings.clearArrivalTimeAria,
            timePickerOptions: DateSelectorTimeFields.buildTimePickerOptions(arrivalBounds),
            validateTime: (timeValue) => !DayPlannerScheduleController.resolveArrivalTimeValidationError(
               timeValue,
               arrivalBounds,
               getDepartureTime(),
               dayPlannerStrings
            ),
            resolveInvalidMessage: (timeValue) => (
               DayPlannerScheduleController.resolveArrivalTimeValidationError(
                  timeValue,
                  arrivalBounds,
                  getDepartureTime(),
                  dayPlannerStrings
               )
            ),
            invalidMessage: dayPlannerStrings.arrivalTimeInvalid,
         }),
         makeTimeInput({
            label: dayPlannerStrings.departureInputLabel,
            value: departureTime,
            onChange: onDepartureTimeChange,
            clearAriaLabel: dayPlannerStrings.clearDepartureTimeAria,
            timePickerOptions: DateSelectorTimeFields.buildTimePickerOptions(departureBounds),
            validateTime: (timeValue) => !DayPlannerScheduleController.resolveDepartureTimeValidationError(
               timeValue,
               departureBounds,
               getArrivalTime(),
               dayPlannerStrings
            ),
            resolveInvalidMessage: (timeValue) => (
               DayPlannerScheduleController.resolveDepartureTimeValidationError(
                  timeValue,
                  departureBounds,
                  getArrivalTime(),
                  dayPlannerStrings
               )
            ),
            invalidMessage: dayPlannerStrings.departureTimeInvalid,
         })
      );
   }
}
