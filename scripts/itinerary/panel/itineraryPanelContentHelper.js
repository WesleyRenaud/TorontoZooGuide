import { BulkScheduleItineraryNotEnoughTimeFragment } from './bulkScheduleItineraryNotEnoughTimeFragment.js';
import { DayPlannerBuilder } from './components/dayPlannerBuilder.js';
import { DayPlannerActionPresenter } from './dayPlannerActionPresenter.js';
import { ItineraryEventTypes } from '../itineraryEventTypes.js';
import { ItineraryPanelFocus } from './itineraryPanelFocus.js';
import { ItineraryPanelScheduleHandler } from './itineraryPanelScheduleHandler.js';
import { ItineraryService } from '../itineraryService.js';
import { Strings } from '../../strings.js';

export class ItineraryPanelContentHelper {
   static appendDayPlannerViewWithHours(
      dayPlannerView,
      zooHours,
      itinerary = {},
      timeHandlers = {},
      {
         onPanelRefresh,
         deps = {},
      } = {}
   ) {
      const {
         openModule = ItineraryPanelScheduleHandler.openScheduleItemModule,
         bulkSchedule = ItineraryService.bulkScheduleItinerary,
         unscheduleAll = ItineraryService.unscheduleAllItineraryItems,
         hasNotEnoughTimeIssue = BulkScheduleItineraryNotEnoughTimeFragment.hasBulkScheduleItineraryNotEnoughTimeIssue,
         setActionFeedback = DayPlannerActionPresenter.setPendingDayPlannerActionFeedback,
         buildEventTypes = ItineraryEventTypes.buildSchedulableEventTypes,
         buildScheduleHandlers = ItineraryPanelScheduleHandler.buildItineraryPanelScheduleHandlers,
         makeDayPlanner = DayPlannerBuilder.makeDayPlannerPreview,
         genericErrorMessage = Strings.itinerary.errors.generic,
      } = deps;

      const scheduleHandlers = buildScheduleHandlers(itinerary, {
         onPanelRefresh,
         deps,
      });

      const queueActionFeedback = async (feedback) => {
         setActionFeedback(feedback);

         await onPanelRefresh();
      };

      dayPlannerView.appendChild(
         makeDayPlanner(zooHours, itinerary, timeHandlers, {
            onScheduleItemClick: () => {
               openModule({
                  itinerary,
                  eventTypes: buildEventTypes(itinerary.itineraryConfig),
                  onScheduled: async () => {
                     ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_SCHEDULE_ITEM);

                     await onPanelRefresh();
                  },
               }, deps);
            },
            onRebuildScheduleClick: async () => {
               const applyRebuildResult = async (result) => {
                  if (result.errorType) {
                     await queueActionFeedback({
                        variant: 'error',
                        message: result.message || genericErrorMessage,
                     });
                     return;
                  }

                  await onPanelRefresh();

                  if (hasNotEnoughTimeIssue(result.issues)) {
                     await queueActionFeedback({
                        variant: 'error',
                        message: (
                           Strings.itinerary.confirmation
                              .bulkScheduleItineraryNotEnoughTimeMessage
                        ),
                     });
                     return;
                  }

                  await queueActionFeedback({
                     variant: 'success',
                     message: Strings.itinerary.dayPlanner.rebuildScheduleSuccess,
                  });
               };

               ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);

               try {
                  await applyRebuildResult(await bulkSchedule());
               }
               catch (err) {
                  console.error(Strings.itinerary.errors.failedToRebuildSchedule, err);
                  await queueActionFeedback({
                     variant: 'error',
                     message: err?.message || genericErrorMessage,
                  });
               }
            },
            onUnscheduleAllItemsClick: async () => {
               ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_UNSCHEDULE_ALL);

               try {
                  const result = await unscheduleAll();

                  if (result.errorType) {
                     await queueActionFeedback({
                        variant: 'error',
                        message: result.message || genericErrorMessage,
                     });
                     return;
                  }

                  await queueActionFeedback({
                     variant: 'success',
                     message: Strings.itinerary.dayPlanner.unscheduleAllSuccess,
                  });
               }
               catch (err) {
                  console.error(Strings.itinerary.errors.failedToUnscheduleAll, err);
                  await queueActionFeedback({
                     variant: 'error',
                     message: err?.message || genericErrorMessage,
                  });
               }
            },
            scheduleHandlers,
         })
      );
   }
}
