from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

import pytest

from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_provider import ZooHoursProvider
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord

DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
DATE_2026_06_22 = DateValues.date_key_string( date( 2026, 6, 22 ) )
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_12_25 = DateValues.date_key_string( date( 2026, 12, 25 ) )
TIME_09_00 = DateValues.time_key_string( time( 9, 0 ) )
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_15_00 = DateValues.time_key_string( time( 15, 0 ) )
TIME_16_00 = DateValues.time_key_string( time( 16, 0 ) )
TIME_17_00 = DateValues.time_key_string( time( 17, 0 ) )
TIME_18_00 = DateValues.time_key_string( time( 18, 0 ) )
TIME_19_00 = DateValues.time_key_string( time( 19, 0 ) )

ZOO_HOURS_PROVIDER_SCHEMA = """
CREATE TABLE ZooHours (
   OPERATING_DATE       TEXT        NOT NULL PRIMARY KEY,
   EARLY_ADMISSION_TIME TEXT,
   OPEN_TIME            TEXT        NOT NULL,
   LAST_ADMISSION_TIME  TEXT        NOT NULL,
   CLOSE_TIME           TEXT        NOT NULL
);
"""

JUNE_20_ROW = (
   DATE_2026_06_20,
   TIME_09_00,
   TIME_09_30,
   TIME_18_00,
   TIME_19_00,
)
JUNE_22_ROW = (
   DATE_2026_06_22,
   None,
   TIME_09_30,
   TIME_17_00,
   TIME_18_00,
)
DECEMBER_25_ROW = (
   DATE_2026_12_25,
   None,
   TIME_11_00,
   TIME_15_00,
   TIME_16_00,
)


@pytest.fixture
def zoo_hours_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ZOO_HOURS_PROVIDER_SCHEMA )
   conn.executemany(
      """   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      [
         JUNE_20_ROW,
         JUNE_22_ROW,
         DECEMBER_25_ROW,
      ],
   )
   conn.commit()

   yield conn

   conn.close()


def Test_FetchZooHoursRecord_TestJune20_ExpectEarlyAdmissionHours(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_06_20 )

   assert record is not None
   assert record.operating_date == DATE_2026_06_20
   assert record.early_admission_time == TIME_09_00
   assert record.open_time == TIME_09_30
   assert record.last_admission_time == TIME_18_00
   assert record.close_time == TIME_19_00


def Test_FetchZooHoursRecord_TestJune22_ExpectStandardHours(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_06_22 )

   assert record is not None
   assert record.early_admission_time is None
   assert record.open_time == TIME_09_30
   assert record.last_admission_time == TIME_17_00
   assert record.close_time == TIME_18_00


def Test_FetchZooHoursRecord_TestDecember25_ExpectHolidayHours(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_12_25 )

   assert record is not None
   assert record.early_admission_time is None
   assert record.open_time == TIME_11_00
   assert record.last_admission_time == TIME_15_00
   assert record.close_time == TIME_16_00


def Test_FetchZooHoursRecord_TestMissingDate_ExpectNone(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   zoo_hours_record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DateValues.date_key_string( date( 2026, 1, 1 ) ) )

   assert zoo_hours_record is None


def Test_FetchZooHoursRecordsBetween_TestInclusiveEndDate_ExpectOrderedRange(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   records = ZooHoursProvider.fetch_zoo_hours_records_between(
      zoo_hours_provider_conn,
      DATE_2026_06_20,
      DATE_2026_06_22 )

   assert [
      (
         record.operating_date,
         record.early_admission_time,
         record.open_time,
         record.last_admission_time,
         record.close_time,
      )
      for record in records
   ] == [
      JUNE_20_ROW,
      JUNE_22_ROW,
   ]


def Test_FetchZooHoursRecordsBetween_TestOpenEnded_ExpectFromStartOnward(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   records = ZooHoursProvider.fetch_zoo_hours_records_between(
      zoo_hours_provider_conn,
      DATE_2026_06_22 )

   assert [
      record.operating_date
      for record in records
   ] == [
      DATE_2026_06_22,
      DATE_2026_12_25,
   ]


def Test_FetchZooHoursRecordsBetween_TestEmptyRange_ExpectEmptyList(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   zoo_hours_records_between = ZooHoursProvider.fetch_zoo_hours_records_between(
      zoo_hours_provider_conn,
      DATE_2026_07_01,
      DateValues.date_key_string( date( 2026, 7, 31 ) ) )

   assert zoo_hours_records_between == []


def Test_SaveZooHours_TestNewDate_ExpectStored(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   saved = ZooHoursProvider.save_zoo_hours(
      zoo_hours_provider_conn,
      ZooHoursRecord(
         operating_date=DATE_2026_07_01,
         early_admission_time=None,
         open_time=TIME_09_30,
         last_admission_time=TIME_16_00,
         close_time=TIME_17_00,
      ) )

   record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_07_01 )

   assert saved is True
   assert record is not None
   assert record.open_time == TIME_09_30
   assert record.close_time == TIME_17_00
   assert record.early_admission_time is None


def Test_SaveZooHours_TestExistingDate_ExpectUpdated(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   saved = ZooHoursProvider.save_zoo_hours(
      zoo_hours_provider_conn,
      ZooHoursRecord(
         operating_date=DATE_2026_06_20,
         early_admission_time=None,
         open_time=TIME_10_00,
         last_admission_time=TIME_17_00,
         close_time=TIME_18_00,
      ) )

   record = ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_06_20 )

   assert saved is True
   assert record is not None
   assert record.early_admission_time is None
   assert record.open_time == TIME_10_00
   assert record.last_admission_time == TIME_17_00
   assert record.close_time == TIME_18_00


def Test_DeleteZooHours_TestExistingDate_ExpectRemoved(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   deleted = ZooHoursProvider.delete_zoo_hours(
      zoo_hours_provider_conn,
      DATE_2026_06_22 )

   assert deleted is True
   assert ZooHoursProvider.fetch_zoo_hours_record(
      zoo_hours_provider_conn,
      DATE_2026_06_22 ) is None


def Test_DeleteZooHours_TestMissingDate_ExpectFalse(
      zoo_hours_provider_conn: sqlite3.Connection ) -> None:
   deleted = ZooHoursProvider.delete_zoo_hours(
      zoo_hours_provider_conn,
      DATE_2026_07_01 )

   assert deleted is False
