from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_schedule_name_provider import GuardiansTalkScheduleNameProvider
from api.guardians.domain.guardians_talk_option import GuardiansTalkOption
from api.shared.date_values import DateValues

DATE_2026_08_01 = DateValues.date_key_string( date( 2026, 8, 1 ) )
DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )
DATE_2026_09_15 = DateValues.date_key_string( date( 2026, 9, 15 ) )
DATE_2026_09_30 = DateValues.date_key_string( date( 2026, 9, 30 ) )
DATE_2026_10_01 = DateValues.date_key_string( date( 2026, 10, 1 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
LION = TestPlaces.animals.AFRICAN_LION
TIGER = TestPlaces.animals.AMUR_TIGER
AFRICA = TestPlaces.exhibits.AFRICA_SAVANNA
EURASIA = TestPlaces.exhibits.EURASIA_WILDS

GUARDIANS_TALK_SCHEDULE_SCHEMA = """
CREATE TABLE GuardiansTalkSchedule (
   TALK_NAME           TEXT NOT NULL,
   LOCATION            TEXT NOT NULL,
   ENCLOSURE_NAME      TEXT,
   SCHEDULE_START_DATE TEXT NOT NULL,
   SCHEDULE_END_DATE   TEXT,
   TALK_TIME           TEXT NOT NULL,
   PRIMARY KEY ( TALK_NAME, LOCATION, TALK_TIME, SCHEDULE_START_DATE )
);
"""


@pytest.fixture
def guardians_talk_schedule_name_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( GUARDIANS_TALK_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def _insert_schedule(
      conn: sqlite3.Connection,
      *,
      talk_name: str,
      location: str,
      start_date: str,
      end_date: str | None,
      talk_time: str = DateValues.display_time_string( time( 11, 0 ) ),
      enclosure_name: str | None = None ) -> None:
   conn.execute(
      """   INSERT INTO GuardiansTalkSchedule (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               TALK_TIME
            )
            VALUES ( ?, ?, ?, ?, ?, ? );
      """,
      (
         talk_name,
         location,
         enclosure_name,
         start_date,
         end_date,
         talk_time,
      ) )
   conn.commit()


def Test_FetchScheduledTalkNames_TestEmpty_ExpectEmptyList(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == []


def Test_FetchScheduledTalkNames_TestCurrentAndFuture_ExpectDistinctSortedTalks(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30,
      talk_time=TIME_2_00_PM )
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=TIGER,
      location=AFRICA,
      start_date=DATE_2026_10_01,
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )

   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == [
      GuardiansTalkOption( name=LION ),
      GuardiansTalkOption( name=TIGER ),
   ]


def Test_FetchScheduledTalkNames_TestSameTalkName_ExpectEnclosureNames(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   talk_name = TestPlaces.animals.MASAI_GIRAFFE
   giraffe_house = TestPlaces.exhibits.GIRAFFE_HOUSE
   outdoor = TestPlaces.enclosures.OUTDOOR

   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=talk_name,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30,
      enclosure_name=outdoor )
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=talk_name,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30,
      talk_time=TIME_2_00_PM,
      enclosure_name=giraffe_house )

   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == [
      GuardiansTalkOption(
         name=talk_name,
         enclosure_names=[ giraffe_house, outdoor ] ),
   ]


def Test_FetchScheduledTalkNames_TestExpired_ExpectExcluded(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_08_01,
      end_date=DATE_2026_09_15 )

   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == []


def Test_FetchScheduledTalkNames_TestEndingToday_ExpectIncluded(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == [ GuardiansTalkOption( name=LION ) ]


def Test_FetchScheduledTalkNames_TestOtherLocation_ExpectExcluded(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=TIGER,
      location=EURASIA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )

   scheduled_talk_names = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_names(
      guardians_talk_schedule_name_conn,
      TODAY,
      AFRICA )

   assert scheduled_talk_names == []


def Test_FetchScheduledTalkLocations_TestEmpty_ExpectEmptyList(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   scheduled_talk_locations = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_locations(
      guardians_talk_schedule_name_conn,
      TODAY )

   assert scheduled_talk_locations == []


def Test_FetchScheduledTalkLocations_TestCurrentAndFuture_ExpectDistinctSortedLocations(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=TIGER,
      location=EURASIA,
      start_date=DATE_2026_10_01,
      end_date=None )

   scheduled_talk_locations = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_locations(
      guardians_talk_schedule_name_conn,
      TODAY )

   assert scheduled_talk_locations == [ AFRICA, EURASIA ]


def Test_FetchScheduledTalkLocations_TestExpired_ExpectExcluded(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_08_01,
      end_date=DATE_2026_09_15 )

   scheduled_talk_locations = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_locations(
      guardians_talk_schedule_name_conn,
      TODAY )

   assert scheduled_talk_locations == []


def Test_FetchScheduledTalkLocations_TestEndingToday_ExpectIncluded(
      guardians_talk_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      guardians_talk_schedule_name_conn,
      talk_name=LION,
      location=AFRICA,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   scheduled_talk_locations = GuardiansTalkScheduleNameProvider.fetch_scheduled_talk_locations(
      guardians_talk_schedule_name_conn,
      TODAY )

   assert scheduled_talk_locations == [ AFRICA ]
