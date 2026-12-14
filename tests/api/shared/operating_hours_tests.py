from __future__ import annotations

from datetime import time

from api.shared.calendar_dates import DateValues
from api.shared.operating_hours import OperatingHours

TIME_4_00_PM = DateValues.display_time_string( time( 16, 0 ) )

def Test_FromScheduleTimes_TestValidTimes_ExpectSecondsRange() -> None:
   open_time = DateValues.display_time_string( time( 10, 0 ) )
   close_time = TIME_4_00_PM

   hours = OperatingHours.from_schedule_times( open_time, close_time )

   assert hours is not None
   assert hours.open_seconds == DateValues.time_value_in_seconds( open_time )
   assert hours.close_seconds == DateValues.time_value_in_seconds( close_time )


def Test_FromScheduleTimes_TestMissingOpenTime_ExpectNone() -> None:
   open_time = None
   close_time = TIME_4_00_PM

   hours = OperatingHours.from_schedule_times( open_time, close_time )

   assert hours is None
