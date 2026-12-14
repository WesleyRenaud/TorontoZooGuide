from __future__ import annotations

from datetime import time

from api.models.itinerary_event import ItineraryEvent
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryEventType
from api.shared.enums.item_type import ItemType


LUNCH_START_TIME = DateValues.display_time_string( time( 12, 0 ) )
LUNCH_END_TIME = DateValues.add_minutes_to_time( LUNCH_START_TIME, 30 )


def Test_ToDict_TestLunchEvent_ExpectFrontendShape() -> None:
   event = ItineraryEvent(
      event_type=ItineraryEventType.LUNCH,
      start_time=LUNCH_START_TIME,
      end_time=LUNCH_END_TIME )

   result = event.to_dict()

   assert result == {
      'event_type': ItineraryEventType.LUNCH.value,
      'start_time': LUNCH_START_TIME,
      'end_time': LUNCH_END_TIME,
      'type': ItemType.ITINERARY_EVENT.value,
   }
