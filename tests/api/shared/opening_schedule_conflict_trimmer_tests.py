from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from datetime import timedelta
from typing import cast
from typing import NamedTuple

from api.shared.date_values import DateValues
from api.shared.opening_schedule_conflict_delete_enclosed_trimmer import OpeningScheduleConflictDeleteEnclosedTrimmer
from api.shared.opening_schedule_conflict_shorten_end_trimmer import OpeningScheduleConflictShortenEndTrimmer
from api.shared.opening_schedule_conflict_shorten_start_trimmer import OpeningScheduleConflictShortenStartTrimmer
from api.shared.opening_schedule_conflict_split_wrap_trimmer import OpeningScheduleConflictSplitWrapTrimmer
from api.shared.opening_schedule_conflict_trimmer import OpeningScheduleConflictTrimmer
from api.shared.opening_schedule_date_resolver import OpeningScheduleDateResolver
from api.types import Types

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )

class ScheduleDates( NamedTuple ):
   start_date: str | None
   end_date: str | None


@dataclass
class SampleConflict():
   schedule_start_date: str
   schedule_end_date: str | None


@dataclass
class SampleSchedule():
   start_date: str
   end_date: str | None


STUB_CONNECTION = cast( Types.Connection, None )


def Test_DeleteEnclosedTrimmer_TestFullyEnclosedConflict_ExpectDeleteCalled() -> None:
   conflict_start_date = date( 2026, 6, 10 )
   conflict_end_date = date( 2026, 6, 20 )
   new_start_date = date( 2026, 6, 1 )
   new_end_date = date( 2026, 6, 30 )
   conflict = SampleConflict(
      schedule_start_date=conflict_start_date.isoformat(),
      schedule_end_date=conflict_end_date.isoformat() )
   deleted: list[ SampleConflict ] = []

   trimmed = OpeningScheduleConflictDeleteEnclosedTrimmer.try_trim(
      STUB_CONNECTION,
      conflict,
      conflict_start_date=conflict_start_date,
      conflict_end_date=conflict_end_date,
      new_start_date=new_start_date,
      new_end_date=new_end_date,
      delete_conflict=lambda _conn, item: deleted.append( item ) )

   assert trimmed is True
   assert deleted == [ conflict ]


def Test_DeleteEnclosedTrimmer_TestPartialOverlap_ExpectNoTrim() -> None:
   conflict_start_date = date( 2026, 6, 1 )
   conflict_end_date = date( 2026, 6, 30 )
   new_start_date = date( 2026, 6, 10 )
   new_end_date = date( 2026, 6, 20 )

   trimmed = OpeningScheduleConflictDeleteEnclosedTrimmer.try_trim(
      STUB_CONNECTION,
      SampleConflict(
         schedule_start_date=conflict_start_date.isoformat(),
         schedule_end_date=conflict_end_date.isoformat() ),
      conflict_start_date=conflict_start_date,
      conflict_end_date=conflict_end_date,
      new_start_date=new_start_date,
      new_end_date=new_end_date,
      delete_conflict=lambda _conn, _item: None )

   assert trimmed is False


def Test_ShortenEndTrimmer_TestOverlapAtStart_ExpectEndShortened() -> None:
   conflict_start_date = date( 2026, 6, 1 )
   conflict_end_date = date( 2026, 6, 15 )
   new_start_date = date( 2026, 6, 10 )
   new_end_date = date( 2026, 6, 30 )
   conflict = SampleConflict(
      schedule_start_date=conflict_start_date.isoformat(),
      schedule_end_date=conflict_end_date.isoformat() )
   updates: list[ ScheduleDates ] = []

   trimmed = OpeningScheduleConflictShortenEndTrimmer.try_trim(
      STUB_CONNECTION,
      conflict,
      conflict_start_date=conflict_start_date,
      conflict_end_date=conflict_end_date,
      new_start_date=new_start_date,
      new_end_date=new_end_date,
      conflict_start_attr='schedule_start_date',
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ) )

   assert trimmed is True
   assert updates == [ ScheduleDates(
      conflict.schedule_start_date,
      OpeningScheduleDateResolver.format_date(
         new_start_date - timedelta( days=1 ) ),
   ) ]


def Test_ShortenStartTrimmer_TestOverlapAtEnd_ExpectStartMovedForward() -> None:
   conflict_start_date = date( 2026, 6, 15 )
   conflict_end_date = date( 2026, 6, 30 )
   new_start_date = date( 2026, 6, 1 )
   new_end_date = date( 2026, 6, 20 )
   conflict = SampleConflict(
      schedule_start_date=conflict_start_date.isoformat(),
      schedule_end_date=conflict_end_date.isoformat() )
   updates: list[ ScheduleDates ] = []

   trimmed = OpeningScheduleConflictShortenStartTrimmer.try_trim(
      STUB_CONNECTION,
      conflict,
      conflict_start_date=conflict_start_date,
      conflict_end_date=conflict_end_date,
      new_start_date=new_start_date,
      new_end_date=new_end_date,
      conflict_end_attr='schedule_end_date',
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ) )

   assert trimmed is True
   assert updates == [ ScheduleDates(
      OpeningScheduleDateResolver.format_date(
         new_end_date + timedelta( days=1 ) ),
      conflict.schedule_end_date,
   ) ]


def Test_SplitWrapTrimmer_TestConflictWrapsNewSchedule_ExpectSplitAroundNewRange() -> None:
   new_start_date = date( 2026, 6, 10 )
   new_end_date = date( 2026, 6, 20 )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_01,
      schedule_end_date=DATE_2026_06_30 )
   updates: list[ ScheduleDates ] = []
   copies: list[ ScheduleDates ] = []

   OpeningScheduleConflictSplitWrapTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      new_start_date=new_start_date,
      new_end_date=new_end_date,
      conflict_start_attr='schedule_start_date',
      conflict_end_attr='schedule_end_date',
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ),
      insert_copy=lambda _conn, _item, start_date, end_date: copies.append(
         ScheduleDates( start_date, end_date ) ) )

   assert updates == [ ScheduleDates(
      conflict.schedule_start_date,
      OpeningScheduleDateResolver.format_date(
         new_start_date - timedelta( days=1 ) ),
   ) ]
   assert copies == [ ScheduleDates(
      OpeningScheduleDateResolver.format_date(
         new_end_date + timedelta( days=1 ) ),
      conflict.schedule_end_date,
   ) ]


def Test_ConflictTrimmer_TestEnclosedConflict_ExpectDeletePath() -> None:
   conflict = SampleConflict(
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 10 ) ),
      schedule_end_date=DateValues.date_key_string( date( 2026, 6, 20 ) ) )
   schedule = SampleSchedule(
      start_date=DATE_2026_06_01,
      end_date=DATE_2026_06_30 )
   deleted: list[ SampleConflict ] = []

   OpeningScheduleConflictTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      schedule,
      delete_conflict=lambda _conn, item: deleted.append( item ),
      update_dates=lambda *_args: None,
      insert_copy=lambda *_args: None )

   assert deleted == [ conflict ]


def Test_ConflictTrimmer_TestOverlapAtStart_ExpectShortenEndPath() -> None:
   new_start_date = date( 2026, 6, 10 )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_01,
      schedule_end_date=DATE_2026_06_15 )
   schedule = SampleSchedule(
      start_date=new_start_date.isoformat(),
      end_date=DATE_2026_06_30 )
   updates: list[ ScheduleDates ] = []

   OpeningScheduleConflictTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      schedule,
      delete_conflict=lambda _conn, _item: None,
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ),
      insert_copy=lambda *_args: None )

   assert updates == [ ScheduleDates(
      conflict.schedule_start_date,
      OpeningScheduleDateResolver.format_date(
         new_start_date - timedelta( days=1 ) ),
   ) ]


def Test_ConflictTrimmer_TestOverlapAtEnd_ExpectShortenStartPath() -> None:
   new_end_date = date( 2026, 6, 20 )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_15,
      schedule_end_date=DATE_2026_06_30 )
   schedule = SampleSchedule(
      start_date=DATE_2026_06_01,
      end_date=new_end_date.isoformat() )
   updates: list[ ScheduleDates ] = []

   OpeningScheduleConflictTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      schedule,
      delete_conflict=lambda _conn, _item: None,
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ),
      insert_copy=lambda *_args: None )

   assert updates == [ ScheduleDates(
      OpeningScheduleDateResolver.format_date(
         new_end_date + timedelta( days=1 ) ),
      conflict.schedule_end_date,
   ) ]


def Test_ConflictTrimmer_TestConflictWrapsSchedule_ExpectSplitWrapPath() -> None:
   new_start_date = date( 2026, 6, 10 )
   new_end_date = date( 2026, 6, 20 )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_01,
      schedule_end_date=DATE_2026_06_30 )
   schedule = SampleSchedule(
      start_date=new_start_date.isoformat(),
      end_date=new_end_date.isoformat() )
   updates: list[ ScheduleDates ] = []
   copies: list[ ScheduleDates ] = []

   OpeningScheduleConflictTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      schedule,
      delete_conflict=lambda _conn, _item: None,
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ),
      insert_copy=lambda _conn, _item, start_date, end_date: copies.append(
         ScheduleDates( start_date, end_date ) ) )

   assert updates == [ ScheduleDates(
      conflict.schedule_start_date,
      OpeningScheduleDateResolver.format_date(
         new_start_date - timedelta( days=1 ) ),
   ) ]
   assert copies == [ ScheduleDates(
      OpeningScheduleDateResolver.format_date(
         new_end_date + timedelta( days=1 ) ),
      conflict.schedule_end_date,
   ) ]


def Test_SplitWrapTrimmer_TestOpenEndedNewSchedule_ExpectNoTrailingCopy() -> None:
   new_start_date = date( 2026, 6, 10 )
   conflict = SampleConflict(
      schedule_start_date=DATE_2026_06_01,
      schedule_end_date=DATE_2026_06_30 )
   updates: list[ ScheduleDates ] = []
   copies: list[ ScheduleDates ] = []

   OpeningScheduleConflictSplitWrapTrimmer.trim(
      STUB_CONNECTION,
      conflict,
      new_start_date=new_start_date,
      new_end_date=date.max,
      conflict_start_attr='schedule_start_date',
      conflict_end_attr='schedule_end_date',
      update_dates=lambda _conn, _item, start_date, end_date: updates.append(
         ScheduleDates( start_date, end_date ) ),
      insert_copy=lambda _conn, _item, start_date, end_date: copies.append(
         ScheduleDates( start_date, end_date ) ) )

   assert updates == [ ScheduleDates(
      conflict.schedule_start_date,
      OpeningScheduleDateResolver.format_date(
         new_start_date - timedelta( days=1 ) ),
   ) ]
   assert copies == []
