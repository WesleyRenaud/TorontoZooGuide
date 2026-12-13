from __future__ import annotations

from typing import TypeAlias

from ...attraction_schedule_item_key import AttractionScheduleItemKey
from ...guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from ....shared.enums import ItineraryEventType
from ...transportation_schedule_item_key import TransportationScheduleItemKey
from ....walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from ...wild_encounter_schedule_item_key import WildEncounterScheduleItemKey


class ScheduleItemKey():
   Key: TypeAlias = (
      ViewingSpotNameKey
      | AttractionScheduleItemKey
      | TransportationScheduleItemKey
      | GuardiansTalkScheduleItemKey
      | WildEncounterScheduleItemKey
      | ItineraryEventType
   )
