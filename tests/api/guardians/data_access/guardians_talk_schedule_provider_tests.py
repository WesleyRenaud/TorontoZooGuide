from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_schedule_provider import GuardiansTalkScheduleProvider
from api.guardians.data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from api.guardians.scheduling.guardians_talk_schedule_end_input import GuardiansTalkScheduleEndInput
from api.guardians.scheduling.guardians_talk_schedule_input import GuardiansTalkScheduleInput
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
DATE_2026_07_31 = DateValues.date_key_string( date( 2026, 7, 31 ) )
DATE_2026_08_01 = DateValues.date_key_string( date( 2026, 8, 1 ) )
DATE_2026_08_31 = DateValues.date_key_string( date( 2026, 8, 31 ) )
DATE_2026_11_02 = DateValues.date_key_string( date( 2026, 11, 2 ) )
UPDATED_TALK_HOURS = 'Updated talk hours.'

TALK_NAME = TestPlaces.animals.AFRICAN_LION
LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
X_COORD = 1.5
Y_COORD = 2.5
MAXIMUM_DURATION = 20
TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )
SECOND_TALK_TIME = DateValues.display_time_string( time( 14, 0 ) )
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
MESSAGE = 'Summer talk hours.'

SCHEDULE_PROVIDER_SCHEMA = """
PRAGMA foreign_keys=OFF;

CREATE TABLE MeetTheGuardiansTalk (
   NAME             TEXT    NOT NULL,
   LOCATION         TEXT    NOT NULL,
   X_COORD          FLOAT   NOT NULL,
   Y_COORD          FLOAT   NOT NULL,
   MAXIMUM_DURATION INTEGER NOT NULL,
   ENCLOSURE_NAME   TEXT,
   PRIMARY KEY ( NAME, LOCATION, ENCLOSURE_NAME )
);

CREATE TABLE GuardiansTalkSchedule (
   TALK_NAME           TEXT NOT NULL,
   LOCATION            TEXT NOT NULL,
   ENCLOSURE_NAME      TEXT,
   SCHEDULE_START_DATE DATE NOT NULL,
   SCHEDULE_END_DATE   DATE,
   MONDAY              BOOL NOT NULL DEFAULT 0,
   TUESDAY             BOOL NOT NULL DEFAULT 0,
   WEDNESDAY           BOOL NOT NULL DEFAULT 0,
   THURSDAY            BOOL NOT NULL DEFAULT 0,
   FRIDAY              BOOL NOT NULL DEFAULT 0,
   SATURDAY            BOOL NOT NULL DEFAULT 0,
   SUNDAY              BOOL NOT NULL DEFAULT 0,
   TALK_TIME           TEXT NOT NULL,
   SCHEDULE_MESSAGE    TEXT,
   PRIMARY KEY ( TALK_NAME, LOCATION, ENCLOSURE_NAME, TALK_TIME, SCHEDULE_START_DATE )
);

CREATE TABLE GuardiansTalkCancellation (
   TALK_NAME         TEXT NOT NULL,
   LOCATION          TEXT NOT NULL,
   ENCLOSURE_NAME    TEXT,
   CANCELLATION_DATE DATE NOT NULL,
   TALK_TIME         TEXT NOT NULL,
   PRIMARY KEY ( TALK_NAME, LOCATION, ENCLOSURE_NAME, CANCELLATION_DATE, TALK_TIME )
);
"""


@pytest.fixture
def schedule_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( SCHEDULE_PROVIDER_SCHEMA )
   conn.execute(
      """   INSERT INTO MeetTheGuardiansTalk (
               NAME, LOCATION, ENCLOSURE_NAME, X_COORD, Y_COORD, MAXIMUM_DURATION
            ) VALUES ( ?, ?, NULL, ?, ?, ? );
      """,
      ( TALK_NAME, LOCATION, X_COORD, Y_COORD, MAXIMUM_DURATION ),
   )
   conn.commit()

   yield conn

   conn.close()


def _schedule_input(
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      talk_time: str = TALK_TIME,
      monday: bool = True,
      tuesday: bool = True,
      wednesday: bool = True,
      thursday: bool = True,
      friday: bool = True,
      saturday: bool = False,
      sunday: bool = False,
      message: str = MESSAGE,
      enclosure_name: str | None = None ) -> GuardiansTalkScheduleInput:
   return GuardiansTalkScheduleInput(
      talk_name=TALK_NAME,
      location=LOCATION,
      start_date=start_date,
      end_date=end_date,
      talk_time=talk_time,
      monday=monday,
      tuesday=tuesday,
      wednesday=wednesday,
      thursday=thursday,
      friday=friday,
      saturday=saturday,
      sunday=sunday,
      message=message,
      enclosure_name=enclosure_name )


def _schedule_record(
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      talk_time: str = TALK_TIME ) -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=TALK_NAME,
      location=LOCATION,
      x_coord=X_COORD,
      y_coord=Y_COORD,
      maximum_duration=MAXIMUM_DURATION,
      schedule_start_date=start_date,
      schedule_end_date=end_date,
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=False,
      sunday=False,
      talk_time=talk_time )


def _insert_schedule_row(
      conn: sqlite3.Connection,
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      talk_time: str = TALK_TIME,
      monday: int = 1,
      tuesday: int = 1,
      wednesday: int = 1,
      thursday: int = 1,
      friday: int = 1,
      saturday: int = 0,
      sunday: int = 0,
      message: str | None = MESSAGE ) -> None:
   conn.execute(
      """   INSERT INTO GuardiansTalkSchedule (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               MONDAY,
               TUESDAY,
               WEDNESDAY,
               THURSDAY,
               FRIDAY,
               SATURDAY,
               SUNDAY,
               TALK_TIME,
               SCHEDULE_MESSAGE
            ) VALUES ( ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         TALK_NAME,
         LOCATION,
         start_date,
         end_date,
         monday,
         tuesday,
         wednesday,
         thursday,
         friday,
         saturday,
         sunday,
         talk_time,
         message,
      ),
   )


def _fetch_schedule_row(
      conn: sqlite3.Connection,
      *,
      start_date: str,
      talk_time: str = TALK_TIME ) -> sqlite3.Row | None:
   return conn.execute(
      """   SELECT
               TALK_NAME,
               LOCATION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               MONDAY,
               TUESDAY,
               WEDNESDAY,
               THURSDAY,
               FRIDAY,
               SATURDAY,
               SUNDAY,
               TALK_TIME,
               SCHEDULE_MESSAGE
            FROM GuardiansTalkSchedule
            WHERE TALK_NAME = ?
               AND LOCATION = ?
               AND TALK_TIME = ?
               AND SCHEDULE_START_DATE = ?;
      """,
      ( TALK_NAME, LOCATION, talk_time, start_date ) ).fetchone()


def Test_FetchScheduleRecords_TestActiveSchedule_ExpectMappedRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   records = GuardiansTalkScheduleProvider.fetch_schedule_records(
      schedule_provider_conn )

   assert len( records ) == 1
   assert records[ Position.FIRST ] == _schedule_record()


def Test_FetchScheduleRecordsForTalk_TestMatchingTalk_ExpectOrderedRecords(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      talk_time=SECOND_TALK_TIME )
   _insert_schedule_row(
      schedule_provider_conn,
      talk_time=TALK_TIME )
   schedule_provider_conn.commit()

   records = GuardiansTalkScheduleProvider.fetch_schedule_records_for_talk(
      schedule_provider_conn,
      TALK_NAME,
      LOCATION,
      enclosure_name=None )

   assert [ record.talk_time for record in records ] == [
      TALK_TIME,
      SECOND_TALK_TIME,
   ]


def Test_FetchScheduleRecordsForOccurrences_TestMatchingTalk_ExpectSameAsForTalk(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   for_talk = GuardiansTalkScheduleProvider.fetch_schedule_records_for_talk(
      schedule_provider_conn,
      TALK_NAME,
      LOCATION,
      enclosure_name=None )
   for_occurrences = (
      GuardiansTalkScheduleProvider.fetch_schedule_records_for_occurrences(
         schedule_provider_conn,
         TALK_NAME,
         LOCATION,
         enclosure_name=None )
   )

   assert for_occurrences == for_talk


def Test_FetchScheduleRecordsCoveringDate_TestDateInsideRange_ExpectRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   _insert_schedule_row(
      schedule_provider_conn,
      start_date=DATE_2026_07_01,
      end_date=DATE_2026_07_31 )
   schedule_provider_conn.commit()

   records = GuardiansTalkScheduleProvider.fetch_schedule_records_covering_date(
      schedule_provider_conn,
      talk_name=TALK_NAME,
      location=LOCATION,
      talk_time=TALK_TIME,
      occurrence_date=VISIT_DATE,
      enclosure_name=None )

   assert len( records ) == 1
   assert records[ Position.FIRST ].schedule_start_date == START_DATE


def Test_FetchScheduleRecordsCoveringDate_TestOpenEndedSchedule_ExpectRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      start_date=START_DATE,
      end_date=None )
   schedule_provider_conn.commit()

   records = GuardiansTalkScheduleProvider.fetch_schedule_records_covering_date(
      schedule_provider_conn,
      talk_name=TALK_NAME,
      location=LOCATION,
      talk_time=TALK_TIME,
      occurrence_date=DateValues.date_key_string( date( 2026, 12, 1 ) ),
      enclosure_name=None )

   assert len( records ) == 1
   assert records[ Position.FIRST ].schedule_end_date is None


def Test_FetchDayScheduleRecordsFromSchedule_TestNoCancellation_ExpectRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   records = (
      GuardiansTalkScheduleProvider.fetch_day_schedule_records_from_schedule(
         schedule_provider_conn,
         VISIT_DATE )
   )

   assert len( records ) == 1
   assert records[ Position.FIRST ].name == TALK_NAME
   assert records[ Position.FIRST ].talk_time == TALK_TIME


def Test_FetchDayScheduleRecordsFromSchedule_TestEndsOnVisitDate_ExpectRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      end_date=VISIT_DATE )
   schedule_provider_conn.commit()

   records = (
      GuardiansTalkScheduleProvider.fetch_day_schedule_records_from_schedule(
         schedule_provider_conn,
         VISIT_DATE )
   )

   assert len( records ) == 1
   assert records[ Position.FIRST ].name == TALK_NAME


def Test_FetchDayScheduleRecordsFromSchedule_TestEndBeforeStart_ExpectEmpty(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      start_date=DATE_2026_11_02,
      end_date=VISIT_DATE )
   schedule_provider_conn.commit()

   records = (
      GuardiansTalkScheduleProvider.fetch_day_schedule_records_from_schedule(
         schedule_provider_conn,
         DATE_2026_11_02 )
   )

   assert records == []


def Test_FetchScheduleRecordsCoveringDate_TestEndsOnOccurrenceDate_ExpectRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      end_date=VISIT_DATE )
   schedule_provider_conn.commit()

   records = GuardiansTalkScheduleProvider.fetch_schedule_records_covering_date(
      schedule_provider_conn,
      talk_name=TALK_NAME,
      location=LOCATION,
      talk_time=TALK_TIME,
      occurrence_date=VISIT_DATE,
      enclosure_name=None )

   assert len( records ) == 1


def Test_FetchDayScheduleRecordsFromSchedule_TestWithCancellation_ExpectEmpty(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.execute(
      """   INSERT INTO GuardiansTalkCancellation (
               TALK_NAME, LOCATION, ENCLOSURE_NAME, CANCELLATION_DATE, TALK_TIME
            ) VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TALK_NAME, LOCATION, VISIT_DATE, TALK_TIME ),
   )
   schedule_provider_conn.commit()

   records = (
      GuardiansTalkScheduleProvider.fetch_day_schedule_records_from_schedule(
         schedule_provider_conn,
         VISIT_DATE )
   )

   assert records == []


def Test_FetchScheduleTimes_TestCoveringDate_ExpectDistinctOrderedTimes(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      talk_time=SECOND_TALK_TIME )
   _insert_schedule_row(
      schedule_provider_conn,
      talk_time=TALK_TIME )
   schedule_provider_conn.commit()

   schedule_times = GuardiansTalkScheduleProvider.fetch_schedule_times(
      schedule_provider_conn,
      TALK_NAME,
      LOCATION,
      VISIT_DATE,
      enclosure_name=None )

   assert schedule_times == [ TALK_TIME, SECOND_TALK_TIME ]


def Test_FetchScheduleTimes_TestNotStarted_ExpectTime(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      start_date=DATE_2026_11_02,
      end_date=None )
   schedule_provider_conn.commit()

   schedule_times = GuardiansTalkScheduleProvider.fetch_schedule_times(
      schedule_provider_conn,
      TALK_NAME,
      LOCATION,
      VISIT_DATE,
      enclosure_name=None )

   assert schedule_times == [ TALK_TIME ]


def Test_FetchScheduleTimes_TestEndsOnVisitDate_ExpectTime(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      end_date=VISIT_DATE,
      talk_time=TALK_TIME )
   schedule_provider_conn.commit()

   schedule_times = GuardiansTalkScheduleProvider.fetch_schedule_times(
      schedule_provider_conn,
      TALK_NAME,
      LOCATION,
      VISIT_DATE,
      enclosure_name=None )

   assert schedule_times == [ TALK_TIME ]


def Test_ScheduleOverlapsExistingSchedule_TestOverlappingDates_ExpectTrue(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   result = GuardiansTalkScheduleProvider.schedule_overlaps_existing_schedule(
      schedule_provider_conn,
      _schedule_input(
         start_date=VISIT_DATE,
         end_date=DATE_2026_07_15 ) )

   assert result is True


def Test_ScheduleOverlapsExistingSchedule_TestNonOverlappingDates_ExpectFalse(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   result = GuardiansTalkScheduleProvider.schedule_overlaps_existing_schedule(
      schedule_provider_conn,
      _schedule_input(
         start_date=DATE_2026_07_01,
         end_date=DATE_2026_07_31 ) )

   assert result is False


def Test_SaveSchedule_TestNewSchedule_ExpectPersistsAndReturnsTrue(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkScheduleProvider.save_schedule(
      schedule_provider_conn,
      _schedule_input() )

   assert result is True

   row = _fetch_schedule_row( schedule_provider_conn, start_date=START_DATE )

   assert tuple( row ) == (
      TALK_NAME,
      LOCATION,
      START_DATE,
      END_DATE,
      1,
      1,
      1,
      1,
      1,
      0,
      0,
      TALK_TIME,
      MESSAGE,
   )


def Test_SaveSchedule_TestOverlappingSchedule_ExpectReturnsFalse(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   GuardiansTalkScheduleProvider.save_schedule(
      schedule_provider_conn,
      _schedule_input() )

   result = GuardiansTalkScheduleProvider.save_schedule(
      schedule_provider_conn,
      _schedule_input(
         start_date=VISIT_DATE,
         end_date=DATE_2026_07_15,
         message='Overlap.' ) )

   assert result is False

   assert _fetch_schedule_row(
      schedule_provider_conn,
      start_date=VISIT_DATE ) is None


def Test_FetchScheduleConflicts_TestOverlappingSchedule_ExpectConflictRecord(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   conflicts = GuardiansTalkScheduleProvider.fetch_schedule_conflicts(
      schedule_provider_conn,
      _schedule_input(
         start_date=VISIT_DATE,
         end_date=DATE_2026_07_15 ) )

   assert len( conflicts ) == 1
   assert conflicts[ Position.FIRST ].name == TALK_NAME
   assert conflicts[ Position.FIRST ].schedule_start_date == START_DATE
   assert conflicts[ Position.FIRST ].talk_time == TALK_TIME


def Test_FetchScheduleConflicts_TestNonOverlappingSchedule_ExpectEmpty(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   conflicts = GuardiansTalkScheduleProvider.fetch_schedule_conflicts(
      schedule_provider_conn,
      _schedule_input(
         start_date=DATE_2026_07_01,
         end_date=DATE_2026_07_31 ) )

   assert conflicts == []


def Test_DeleteSchedule_TestExistingSchedule_ExpectRemovesRow(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   GuardiansTalkScheduleProvider.delete_schedule(
      schedule_provider_conn,
      _schedule_record() )
   schedule_provider_conn.commit()

   assert _fetch_schedule_row(
      schedule_provider_conn,
      start_date=START_DATE ) is None


def Test_UpdateScheduleDates_TestExistingSchedule_ExpectUpdatesDates(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   GuardiansTalkScheduleProvider.update_schedule_dates(
      schedule_provider_conn,
      _schedule_record(),
      DATE_2026_07_01,
      DATE_2026_07_31 )
   schedule_provider_conn.commit()

   assert _fetch_schedule_row(
      schedule_provider_conn,
      start_date=START_DATE ) is None

   row = _fetch_schedule_row(
      schedule_provider_conn,
      start_date=DATE_2026_07_01 )

   assert row is not None
   assert row[ 'SCHEDULE_START_DATE' ] == DATE_2026_07_01
   assert row[ 'SCHEDULE_END_DATE' ] == DATE_2026_07_31
   assert row[ 'SCHEDULE_MESSAGE' ] == MESSAGE


def Test_InsertCopiedSchedule_TestExistingSchedule_ExpectInsertsCopy(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row( schedule_provider_conn )
   schedule_provider_conn.commit()

   GuardiansTalkScheduleProvider.insert_copied_schedule(
      schedule_provider_conn,
      _schedule_record(),
      DATE_2026_08_01,
      DATE_2026_08_31 )
   schedule_provider_conn.commit()

   row = _fetch_schedule_row(
      schedule_provider_conn,
      start_date=DATE_2026_08_01 )

   assert tuple( row ) == (
      TALK_NAME,
      LOCATION,
      DATE_2026_08_01,
      DATE_2026_08_31,
      1,
      1,
      1,
      1,
      1,
      0,
      0,
      TALK_TIME,
      MESSAGE,
   )
   assert _fetch_schedule_row(
      schedule_provider_conn,
      start_date=START_DATE ) is not None


def Test_InsertOrUpdateSchedule_TestSameStartDate_ExpectUpdatesRow(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   GuardiansTalkScheduleProvider.insert_or_update_schedule(
      schedule_provider_conn,
      _schedule_input( enclosure_name=TestPlaces.enclosures.OUTDOOR ) )
   schedule_provider_conn.commit()

   GuardiansTalkScheduleProvider.insert_or_update_schedule(
      schedule_provider_conn,
      _schedule_input(
         end_date=DATE_2026_07_15,
         saturday=True,
         sunday=True,
         message=UPDATED_TALK_HOURS,
         enclosure_name=TestPlaces.enclosures.OUTDOOR ) )
   schedule_provider_conn.commit()

   row = _fetch_schedule_row( schedule_provider_conn, start_date=START_DATE )

   assert tuple( row ) == (
      TALK_NAME,
      LOCATION,
      START_DATE,
      DATE_2026_07_15,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      TALK_TIME,
      UPDATED_TALK_HOURS,
   )


def Test_SaveScheduleEnd_TestCoveringSchedule_ExpectUpdatesEndDate(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule_row(
      schedule_provider_conn,
      end_date=None )
   schedule_provider_conn.commit()

   result = GuardiansTalkScheduleProvider.save_schedule_end(
      schedule_provider_conn,
      GuardiansTalkScheduleEndInput(
         talk_name=TALK_NAME,
         location=LOCATION,
         schedule_end_date=DATE_2026_06_20,
         talk_time=TALK_TIME ) )

   assert result is True

   row = _fetch_schedule_row( schedule_provider_conn, start_date=START_DATE )

   assert row is not None
   assert row[ 'SCHEDULE_END_DATE' ] == DATE_2026_06_20


def Test_SaveScheduleEnd_TestEndBeforeStart_ExpectStoresEndDate(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   start_date = DATE_2026_11_02

   _insert_schedule_row(
      schedule_provider_conn,
      start_date=start_date,
      end_date=None )
   schedule_provider_conn.commit()

   result = GuardiansTalkScheduleProvider.save_schedule_end(
      schedule_provider_conn,
      GuardiansTalkScheduleEndInput(
         talk_name=TALK_NAME,
         location=LOCATION,
         schedule_end_date=VISIT_DATE,
         talk_time=TALK_TIME ) )

   assert result is True

   row = _fetch_schedule_row( schedule_provider_conn, start_date=start_date )

   assert row is not None
   assert row[ 'SCHEDULE_END_DATE' ] == VISIT_DATE


def Test_SaveScheduleEnd_TestNoMatchingSchedule_ExpectReturnsFalse(
      schedule_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkScheduleProvider.save_schedule_end(
      schedule_provider_conn,
      GuardiansTalkScheduleEndInput(
         talk_name=TALK_NAME,
         location=LOCATION,
         schedule_end_date=DATE_2026_06_20,
         talk_time=TALK_TIME ) )

   assert result is False
