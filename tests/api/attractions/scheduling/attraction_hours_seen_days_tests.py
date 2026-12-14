from __future__ import annotations

from datetime import time

from api.attractions.scheduling.attraction_hours_seen_days import AttractionHoursSeenDays
from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord


def Test_Add_TestMissingOperatingDate_ExpectNone() -> None:
   seen = AttractionHoursSeenDays()
   day = seen.add( ZooHoursRecord(
      operating_date=None,
      early_admission_time=DateValues.display_time_string( time( 9, 0 ) ),
      open_time=DateValues.display_time_string( time( 9, 30 ) ),
      last_admission_time=DateValues.display_time_string( time( 18, 0 ) ),
      close_time=DateValues.display_time_string( time( 19, 0 ) ),
   ) )

   assert day is None
   assert not seen.both_day_kinds()
