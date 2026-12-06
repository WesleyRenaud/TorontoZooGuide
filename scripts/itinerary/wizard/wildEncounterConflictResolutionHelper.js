import { ScheduleConflictChecker } from './scheduleConflictChecker.js';
import { TimedScheduleItemKey } from '../selectors/timedScheduleItemKey.js';

export class WildEncounterConflictResolutionHelper {
   static toConflictResolutionDraftItem(item) {
      if (ScheduleConflictChecker.isGuardiansTalkConflictItem(item)) {
         return {
            name: item.name,
            location: item.location,
         };
      }

      return {
         name: item.name,
         meeting_spot: item.meeting_spot,
      };
   }

   static getDraftItemName(item) {
      if (typeof item === 'string') {
         const wireKey = TimedScheduleItemKey.fromWire(item);

         if (wireKey === null) {
            return item;
         }

         return wireKey.name;
      }

      return item?.name ?? '';
   }
}
