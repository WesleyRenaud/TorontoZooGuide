from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any
from typing import cast
from typing import NamedTuple

import pytest

from api.shared.date_values import DateValues
from api.shared.opening_schedule_conflict_resolution import OpeningScheduleConflictResolution
from api.shared.opening_schedule_conflict_saver import OpeningScheduleConflictSaver
from api.shared.opening_schedule_conflict_trimmer import OpeningScheduleConflictTrimmer
from api.types import Types

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )

class TrimCall( NamedTuple ):
   conflict: SampleConflict
   schedule: SampleSchedule


@dataclass
class SampleSchedule():
   start_date: str
   end_date: str | None


@dataclass
class SampleConflict():
   schedule_start_date: str
   schedule_end_date: str | None


STUB_CONNECTION = cast( Types.Connection, None )


def Test_SaveReplacingOverlaps_TestResolution_ExpectSaverDelegation(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = SampleSchedule( start_date=DATE_2026_06_01, end_date=DATE_2026_06_30 )
   calls: list[ str ] = []

   def save_replacing_overlaps(
         _conn: Types.Connection,
         _schedule: SampleSchedule,
         *,
         fetch_conflicts: Any,
         delete_conflict: Any,
         insert_or_update: Any,
   ) -> bool:
      calls.append( 'save_replacing_overlaps' )
      return True

   monkeypatch.setattr(
      OpeningScheduleConflictSaver,
      'save_replacing_overlaps',
      save_replacing_overlaps )
   resolution = OpeningScheduleConflictResolution(
      fetch_conflicts=lambda _conn, _schedule: [],
      delete_conflict=lambda _conn, _conflict: None,
      insert_or_update=lambda _conn, _schedule: None,
      update_dates=lambda *_args: None,
      insert_copy=lambda *_args: None )

   saved = resolution.save_replacing_overlaps( STUB_CONNECTION, schedule )

   assert saved is True
   assert calls == [ 'save_replacing_overlaps' ]


def Test_TrimConflict_TestResolution_ExpectTrimmerDelegation(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = SampleSchedule( start_date=DateValues.date_key_string( date( 2026, 6, 10 ) ), end_date=DateValues.date_key_string( date( 2026, 6, 20 ) ) )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_01,
      schedule_end_date=DATE_2026_06_30 )
   calls: list[ TrimCall ] = []

   def trim(
         _conn: Types.Connection,
         item: SampleConflict,
         schedule_item: SampleSchedule,
         *,
         delete_conflict: Any,
         update_dates: Any,
         insert_copy: Any,
   ) -> None:
      calls.append( TrimCall( item, schedule_item ) )

   monkeypatch.setattr( OpeningScheduleConflictTrimmer, 'trim', trim )
   resolution = OpeningScheduleConflictResolution(
      fetch_conflicts=lambda _conn, _schedule: [],
      delete_conflict=lambda _conn, _conflict: None,
      insert_or_update=lambda _conn, _schedule: None,
      update_dates=lambda *_args: None,
      insert_copy=lambda *_args: None )

   resolution.trim_conflict( STUB_CONNECTION, conflict, schedule )

   assert calls == [ TrimCall( conflict, schedule ) ]
