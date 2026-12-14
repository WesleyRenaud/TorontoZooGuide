from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import cast
from typing import NamedTuple

from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.opening_schedule_conflict_saver import OpeningScheduleConflictSaver
from api.types import Types

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )

class TrimmedConflict( NamedTuple ):
   conflict: object
   schedule: SampleSchedule


@dataclass
class SampleSchedule():
   start_date: str
   end_date: str | None


@dataclass
class StubConnection():
   commits: int = 0

   def commit( self ) -> None:
      self.commits += 1


def Test_SaveReplacingOverlaps_TestConflicts_ExpectDeleteInsertAndCommit() -> None:
   schedule = SampleSchedule( start_date=DATE_2026_06_01, end_date=DATE_2026_06_30 )
   conn = StubConnection()
   conflicts = [ object(), object() ]
   deleted: list[ object ] = []
   inserted: list[ SampleSchedule ] = []

   saved = OpeningScheduleConflictSaver.save_replacing_overlaps(
      cast( Types.Connection, conn ),
      schedule,
      fetch_conflicts=lambda _conn, _schedule: conflicts,
      delete_conflict=lambda _conn, conflict: deleted.append( conflict ),
      insert_or_update=lambda _conn, item: inserted.append( item ) )

   assert saved is True
   assert deleted == conflicts
   assert inserted == [ schedule ]
   assert conn.commits == 1


def Test_SaveTrimmingOverlaps_TestConflicts_ExpectTrimInsertAndCommit() -> None:
   schedule = SampleSchedule( start_date=DATE_2026_06_01, end_date=DATE_2026_06_30 )
   conn = StubConnection()
   conflicts = [ object() ]
   trimmed: list[ TrimmedConflict ] = []
   inserted: list[ SampleSchedule ] = []

   saved = OpeningScheduleConflictSaver.save_trimming_overlaps(
      cast( Types.Connection, conn ),
      schedule,
      fetch_conflicts=lambda _conn, _schedule: conflicts,
      trim_conflict=lambda _conn, conflict, item: trimmed.append( TrimmedConflict( conflict, item ) ),
      insert_or_update=lambda _conn, item: inserted.append( item ) )

   assert saved is True
   assert trimmed == [ TrimmedConflict( conflicts[ Position.FIRST ], schedule ) ]
   assert inserted == [ schedule ]
   assert conn.commits == 1
