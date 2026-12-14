import { ScheduleItemKeySeparator } from '../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { ScheduleItemKind } from '../../../scripts/shared/enums/scheduleItemKind.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

export function makeScheduledItem(
      label,
      startMinutes,
      maximumDuration = 30,
      anchorSlotMinutes = 570,
      viewingWalkNodeId = '' ) {
   return {
      label,
      startMinutes,
      endMinutes: startMinutes + maximumDuration,
      maximumDuration,
      offsetFraction: (startMinutes - anchorSlotMinutes) / 30,
      anchorSlotMinutes,
      item: {
         species: label,
         start_time: ZooClockTimeHelper.displayString(10, 0),
         end_time: ZooClockTimeHelper.displayString(10, 30),
         viewing_walk_node_id: viewingWalkNodeId,
      },
      scheduleItemKind: ScheduleItemKind.ANIMAL.itemType,
      scheduleItemKey: [label, 'Exhibit'].join(ScheduleItemKeySeparator.VALUE),
      viewingWalkNodeId,
   };
}
