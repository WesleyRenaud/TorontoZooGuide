import { ItineraryClient } from '../../api/itineraryClient.js';
import { ShowScheduleItemFragment } from './components/showScheduleItemFragment.js';
import { DraftStore } from '../draftStore.js';
import { ItineraryEventTypes } from '../itineraryEventTypes.js';
import { ItineraryPanelFocus } from './itineraryPanelFocus.js';
import { ItineraryPanelScheduleHandlersHelper } from './itineraryPanelScheduleHandlersHelper.js';
import { RemoveItineraryItemFragment } from './removeItineraryItemFragment.js';

export class ItineraryPanelScheduleHandler {
   static openScheduleItemModule(
   {
      itinerary = {},
      eventTypes = [],
      onScheduled = null,
      preselectedRow = null,
   } = {},
   deps = {}
) {
      const showModule = deps.showScheduleItemModule ?? ShowScheduleItemFragment.showScheduleItemModule;

      showModule({
         itinerary,
         eventTypes,
         onScheduled,
         preselectedRow,
      });
   }

   static buildItineraryPanelScheduleHandlers(
   itinerary = {},
   {
      onPanelRefresh,
      deps = {},
   } = {}
) {
      const {
         openModule = ItineraryPanelScheduleHandler.openScheduleItemModule,
         unscheduleItem = ItineraryClient.unscheduleItineraryItemRequest,
         removeItem = ItineraryClient.removeItemFromItineraryRequest,
         removeAnimalDraft = DraftStore.removeAnimalFromItineraryAnimalDraft,
         requiresRemoveConfirmation = ItineraryEventTypes.requiresRemoveItineraryItemConfirmation,
         showRemoveConfirmation = RemoveItineraryItemFragment.showRemoveItineraryItemConfirmation,
         buildEventTypes = ItineraryEventTypes.buildSchedulableEventTypes,
         notifyUpdated = ItineraryPanelScheduleHandlersHelper.notifyItineraryUpdated,
      } = deps;

      return {
         onScheduleItineraryItem: (pick) => {
            openModule({
               itinerary,
               eventTypes: buildEventTypes(itinerary.itineraryConfig),
               onScheduled: async () => {
                  ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

                  await onPanelRefresh();
               },
               preselectedRow: pick?.row ?? null,
            }, deps);
         },
         onUnscheduleItineraryItem: async ({ itemType, key }) => {
            ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);
            const result = await unscheduleItem({ itemType, key });
            await notifyUpdated({ result });

            await onPanelRefresh();
         },
         onRemoveItineraryItem: ({ itemType, key }) => {
            const performRemove = async () => {
               ItineraryPanelFocus.requestRemoveNeighborFocus(itemType, key);
               const result = await removeItem({ itemType, key });
               removeAnimalDraft(itemType, key);
               await notifyUpdated({ result });

               await onPanelRefresh();
            };

            if (requiresRemoveConfirmation(itemType, itinerary.itineraryConfig)) {
               showRemoveConfirmation({
                  itemType,
                  key,
                  onConfirm: performRemove,
               });
               return;
            }

            void performRemove();
         },
      };
   }
}
