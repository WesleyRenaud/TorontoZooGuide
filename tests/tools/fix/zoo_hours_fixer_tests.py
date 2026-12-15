from __future__ import annotations

from datetime import date
from datetime import time
from pathlib import Path
import sqlite3

from api.models import ZooHours
from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord
from tools.checks.check_report import CheckReport
from tools.fix.zoo_hours_fixer import ZooHoursFixer

DATE_2026_11_03 = DateValues.date_key_string( date( 2026, 11, 3 ) )
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_15_30 = DateValues.time_key_string( time( 15, 30 ) )
TIME_16_30 = DateValues.time_key_string( time( 16, 30 ) )

SCHEMA = """
CREATE TABLE ZooHours (
   OPERATING_DATE DATE NOT NULL PRIMARY KEY,
   EARLY_ADMISSION_TIME TEXT,
   OPEN_TIME TEXT NOT NULL,
   LAST_ADMISSION_TIME TEXT NOT NULL,
   CLOSE_TIME TEXT NOT NULL
);
"""
WINTER = ZooHours(
   date=DATE_2026_11_03,
   early_admission_time=None,
   open_time=TIME_09_30,
   last_admission_time=TIME_15_30,
   close_time=TIME_16_30,
)
EARLY = ZooHours(
   date=DATE_2026_11_03,
   early_admission_time=DateValues.time_key_string( time( 9, 0 ) ),
   open_time=TIME_09_30,
   last_admission_time=TIME_15_30,
   close_time=TIME_16_30,
)
EXTRA = ZooHours(
   date=DateValues.date_key_string( date( 2026, 11, 4 ) ),
   early_admission_time=None,
   open_time=TIME_09_30,
   last_admission_time=DateValues.time_key_string( time( 17, 0 ) ),
   close_time=DateValues.time_key_string( time( 18, 0 ) ),
)



def _write_database( path: Path, hours: list[ ZooHours ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      """   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            ) VALUES ( ?, ?, ?, ?, ? )
      """,
      [
         (
            item.date,
            item.early_admission_time,
            item.open_time,
            item.last_admission_time,
            item.close_time,
         )
         for item in hours
      ],
   )
   connection.commit()
   connection.close()


def _stored( path: Path ) -> list[ ZooHoursRecord ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      """   SELECT
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            FROM ZooHours
            ORDER BY OPERATING_DATE
      """
   ).fetchall()
   connection.close()
   return [
      ZooHoursRecord(
         operating_date=row[ 0 ],
         early_admission_time=row[ 1 ],
         open_time=row[ 2 ],
         last_admission_time=row[ 3 ],
         close_time=row[ 4 ],
      )
      for row in rows
   ]


def _record( hours: ZooHours ) -> ZooHoursRecord:
   return ZooHoursRecord(
      operating_date=hours.date,
      early_admission_time=hours.early_admission_time,
      open_time=hours.open_time,
      last_admission_time=hours.last_admission_time,
      close_time=hours.close_time,
   )


def Test_Apply_TestNothingToChange_ExpectDatabaseUnchanged( tmp_path: Path ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ WINTER ] )
   CheckReport.reset_fixed_count()

   ZooHoursFixer.apply( database, [], [] )

   assert _stored( database ) == [ _record( WINTER ) ]
   assert CheckReport.fixed_count == 0


def Test_Apply_TestMissingDay_ExpectSaved( tmp_path: Path ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [] )
   CheckReport.reset_fixed_count()

   ZooHoursFixer.apply( database, [ WINTER ], [] )

   assert _stored( database ) == [ _record( WINTER ) ]
   assert CheckReport.fixed_count == 1


def Test_Apply_TestDifferentClocks_ExpectUpdated( tmp_path: Path ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ EARLY ] )
   CheckReport.reset_fixed_count()

   ZooHoursFixer.apply( database, [ WINTER ], [] )

   assert _stored( database ) == [ _record( WINTER ) ]
   assert CheckReport.fixed_count == 1


def Test_Apply_TestAppOnlyDay_ExpectRemoved( tmp_path: Path ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ WINTER, EXTRA ] )
   CheckReport.reset_fixed_count()

   ZooHoursFixer.apply( database, [], [ EXTRA ] )

   assert _stored( database ) == [ _record( WINTER ) ]
   assert CheckReport.fixed_count == 1


def Test_Apply_TestSaveAndRemove_ExpectBoth( tmp_path: Path ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ EXTRA ] )
   CheckReport.reset_fixed_count()

   ZooHoursFixer.apply( database, [ WINTER ], [ EXTRA ] )

   assert _stored( database ) == [ _record( WINTER ) ]
   assert CheckReport.fixed_count == 2
