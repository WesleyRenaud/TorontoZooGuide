from __future__ import annotations

from dataclasses import dataclass
from datetime import time

from api.shared.date_values import DateValues
from api.shared.scheduled_occurrence_sorter import ScheduledOccurrenceSorter


@dataclass
class SampleOccurrence():
   date: str
   time: str


def Test_UniqueSortedByKey_TestDuplicateKeys_ExpectKeepsLastItemPerKey() -> None:
   first = SampleOccurrence( date='2026-06-15', time=DateValues.display_time_string( time( 10, 0 ) ) )
   duplicate = SampleOccurrence( date=first.date, time=first.time )
   later = SampleOccurrence( date='2026-06-16', time=DateValues.display_time_string( time( 11, 0 ) ) )
   occurrences = [ first, duplicate, later ]

   sorted_occurrences = ScheduledOccurrenceSorter.unique_sorted_by_key(
      occurrences,
      key=lambda occurrence: ( occurrence.date, occurrence.time ),
      sort_key=lambda occurrence: ( occurrence.date, occurrence.time ) )

   assert [ ( item.date, item.time ) for item in sorted_occurrences ] == [
      ( duplicate.date, duplicate.time ),
      ( later.date, later.time ),
   ]
