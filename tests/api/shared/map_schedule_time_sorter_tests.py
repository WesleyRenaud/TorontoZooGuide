from __future__ import annotations

from datetime import time

import pytest

from api.shared.calendar_dates import DateValues
from api.shared.map_schedule_time_sorter import MapScheduleTimeSorter

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )

def Test_UniqueSorted_TestDuplicateAndMixedFormats_ExpectNormalizedAscendingTimes() -> None:
   earlier = DateValues.display_time_string( time( 14, 0 ) )
   later = DateValues.display_time_string( time( 15, 30 ) )
   times = [ later, DateValues.time_key_string( time( 15, 30 ) ), earlier, DateValues.time_key_string( time( 14, 0 ) ), 'not-a-time' ]
   canonical_times = [
      DateValues.normalize_schedule_time( earlier ),
      DateValues.normalize_schedule_time( later ),
   ]

   unique_times = MapScheduleTimeSorter.unique_sorted( times )

   assert unique_times == sorted(
      canonical_times,
      key=DateValues.time_value_in_seconds )


def Test_UniqueSorted_TestEmptyInput_ExpectEmptyList() -> None:
   times: list[ str ] = []

   unique_times = MapScheduleTimeSorter.unique_sorted( times )

   assert unique_times == []


def Test_UniqueSorted_TestInvalidTime_ExpectSkipped() -> None:
   valid_time = TIME_10_00_AM
   times = [ 'bad-time', valid_time ]

   unique_times = MapScheduleTimeSorter.unique_sorted( times )

   assert unique_times == [ DateValues.normalize_schedule_time( valid_time ) ]


def Test_UniqueSorted_TestUnparseableSeconds_ExpectSkipped(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   times = [ TIME_10_00_AM ]
   monkeypatch.setattr(
      DateValues,
      'time_value_in_seconds',
      lambda value: None )

   unique_times = MapScheduleTimeSorter.unique_sorted( times )

   assert unique_times == []
