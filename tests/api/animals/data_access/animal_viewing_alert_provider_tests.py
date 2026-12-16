from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_viewing_alert_provider import AnimalViewingAlertProvider
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
UPDATED_ALERT = 'Updated alert.'

SPECIES = TestPlaces.animals.AMUR_TIGER
EXHIBIT = TestPlaces.exhibits.EURASIA_WILDS
ALERT_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
ALERT_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'May be difficult to spot.'

ANIMAL_VIEWING_ALERT_SCHEMA = """
CREATE TABLE AnimalViewingAlert (
   SPECIES              TEXT NOT NULL,
   EXHIBIT              TEXT NOT NULL,
   ALERT_MESSAGE        TEXT,
   ALERT_START_DATE     TEXT,
   ALERT_END_DATE       TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT )
);
"""


@pytest.fixture
def animal_viewing_alert_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_VIEWING_ALERT_SCHEMA )

   yield conn

   conn.close()


def Test_SaveAnimalViewingAlert_TestNewAlert_ExpectPersistsRow(
      animal_viewing_alert_conn: sqlite3.Connection ) -> None:
   result = AnimalViewingAlertProvider.save_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   assert result is True

   row = animal_viewing_alert_conn.execute(
      """   SELECT SPECIES, EXHIBIT, ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            FROM AnimalViewingAlert
            WHERE SPECIES = ?
               AND EXHIBIT = ?;
      """,
      ( SPECIES, EXHIBIT ) ).fetchone()

   assert tuple( row ) == (
      SPECIES,
      EXHIBIT,
      MESSAGE,
      ALERT_START_DATE,
      ALERT_END_DATE,
   )


def Test_SaveAnimalViewingAlert_TestExistingAlert_ExpectReplacesRow(
      animal_viewing_alert_conn: sqlite3.Connection ) -> None:
   AnimalViewingAlertProvider.save_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   result = AnimalViewingAlertProvider.save_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=DATE_2026_07_01,
      alert_end_date=DATE_2026_07_15,
      message=UPDATED_ALERT )

   assert result is True

   rows = animal_viewing_alert_conn.execute(
      """   SELECT ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            FROM AnimalViewingAlert
            WHERE SPECIES = ?
               AND EXHIBIT = ?;
      """,
      ( SPECIES, EXHIBIT ) ).fetchall()

   assert len( rows ) == 1
   assert tuple( rows[ Position.FIRST ] ) == ( UPDATED_ALERT, DATE_2026_07_01, DATE_2026_07_15 )


def Test_DeleteAnimalViewingAlert_TestExistingAlert_ExpectRemovesRow(
      animal_viewing_alert_conn: sqlite3.Connection ) -> None:
   AnimalViewingAlertProvider.save_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   result = AnimalViewingAlertProvider.delete_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT )

   assert result is True

   row = animal_viewing_alert_conn.execute(
      """   SELECT 1
            FROM AnimalViewingAlert
            WHERE SPECIES = ?
               AND EXHIBIT = ?;
      """,
      ( SPECIES, EXHIBIT ) ).fetchone()

   assert row is None


def Test_DeleteAnimalViewingAlert_TestMissingAlert_ExpectFalse(
      animal_viewing_alert_conn: sqlite3.Connection ) -> None:
   result = AnimalViewingAlertProvider.delete_animal_viewing_alert(
      animal_viewing_alert_conn,
      species=SPECIES,
      exhibit=EXHIBIT )

   assert result is False
