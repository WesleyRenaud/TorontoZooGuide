from __future__ import annotations

from datetime import time

from api.itinerary.scheduling.items.parsed_schedule_time_options import ParsedScheduleTimeOptions
from api.shared.date_values import DateValues


def Test_ToDict_TestStartTimeAndDuration_ExpectDictionary() -> None:
   options = ParsedScheduleTimeOptions(
      start_time=DateValues.display_time_string( time( 10, 0 ) ),
      duration_minutes=30 )

   result = options.to_dict()

   assert result[ 'start_time' ] == options.start_time
   assert result[ 'duration_minutes' ] == options.duration_minutes
