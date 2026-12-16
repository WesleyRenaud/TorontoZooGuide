from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_off_display_record import AnimalOffDisplayRecord
from api.animals.data_access.animal_status_provider import AnimalStatusProvider
from api.animals.domain.animal_viewing_scope import AnimalViewingScope
from api.shared.date_values import DateValues

DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
FEMALE_HERD_2 = 'Female Herd'
MALE_HERD_2 = 'Male Herd'
MALE_PADDOCK_CLOSED = 'Male paddock closed.'
SAVANNA_RENO = 'Savanna reno'

SPECIES = 'Wood Bison'
EXHIBIT = TestPlaces.exhibits.CANADIAN_DOMAIN
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Temporarily off display.'
MALE_HERD = AnimalViewingScope.from_enclosure_name( MALE_HERD_2 )
FEMALE_HERD = AnimalViewingScope.from_enclosure_name( FEMALE_HERD_2 )

ANIMAL_STATUS_SCHEMA = """
CREATE TABLE AnimalStatus (
   SPECIES              TEXT NOT NULL,
   EXHIBIT              TEXT NOT NULL,
   VIEWING_SCOPE        TEXT NOT NULL,
   IS_OFF_DISPLAY       INTEGER NOT NULL,
   OFF_DISPLAY_START    TEXT,
   OFF_DISPLAY_END      TEXT,
   OFF_DISPLAY_MESSAGE  TEXT,
   OFF_DISPLAY_FOR_SEASON INTEGER NOT NULL DEFAULT 0,
   CLOSURE_UPDATE_TITLE TEXT,
   CLOSURE_UPDATE_START TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT, VIEWING_SCOPE )
);
"""


@pytest.fixture
def animal_status_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_STATUS_SCHEMA )
   conn.commit()

   yield conn

   conn.close()


def _status_rows( conn: sqlite3.Connection ) -> list[ tuple ]:
   return [
      tuple( row )
      for row in conn.execute(
         """   SELECT
                  VIEWING_SCOPE,
                  IS_OFF_DISPLAY,
                  OFF_DISPLAY_START,
                  OFF_DISPLAY_END,
                  OFF_DISPLAY_MESSAGE,
                  OFF_DISPLAY_FOR_SEASON
               FROM AnimalStatus
               WHERE SPECIES = ?
                  AND EXHIBIT = ?
               ORDER BY VIEWING_SCOPE;
         """,
         ( SPECIES, EXHIBIT ) ).fetchall()
   ]


def Test_SaveAnimalOffDisplayStatus_TestSelectedEnclosures_ExpectPersistsRows(
      animal_status_conn: sqlite3.Connection ) -> None:
   result = AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD, FEMALE_HERD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   assert result is True

   assert _status_rows( animal_status_conn ) == [
      ( FEMALE_HERD_2, 1, START_DATE, END_DATE, MESSAGE, 0 ),
      ( MALE_HERD_2, 1, START_DATE, END_DATE, MESSAGE, 0 ),
   ]


def Test_SaveAnimalOffDisplayStatus_TestOneEnclosure_ExpectLeavesOtherStatus(
      animal_status_conn: sqlite3.Connection ) -> None:
   AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ FEMALE_HERD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   result = AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ],
      start_date=DATE_2026_07_01,
      end_date=DATE_2026_07_15,
      message=MALE_PADDOCK_CLOSED,
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   assert result is True

   assert _status_rows( animal_status_conn ) == [
      ( FEMALE_HERD_2, 1, START_DATE, END_DATE, MESSAGE, 0 ),
      ( MALE_HERD_2, 1, DATE_2026_07_01, DATE_2026_07_15, MALE_PADDOCK_CLOSED, 0 ),
   ]


def Test_SaveAnimalOnDisplayStatus_TestSelectedEnclosures_ExpectClearsThoseStatuses(
      animal_status_conn: sqlite3.Connection ) -> None:
   AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD, FEMALE_HERD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   result = AnimalStatusProvider.save_animal_on_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ] )

   assert result is True

   assert _status_rows( animal_status_conn ) == [
      ( FEMALE_HERD_2, 1, START_DATE, END_DATE, MESSAGE, 0 ),
   ]


def Test_SaveAnimalOnDisplayStatus_TestNoMatchingStatus_ExpectFalse(
      animal_status_conn: sqlite3.Connection ) -> None:
   result = AnimalStatusProvider.save_animal_on_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ] )

   assert result is False


def Test_SaveAnimalOffDisplayStatus_TestOffDisplayForSeason_ExpectPersistsSeasonFlag(
      animal_status_conn: sqlite3.Connection ) -> None:
   result = AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=True,
      closure_update_title=None,
      closure_update_start=None )

   assert result is True

   assert _status_rows( animal_status_conn ) == [
      ( MALE_HERD_2, 1, START_DATE, END_DATE, MESSAGE, 1 ),
   ]


def Test_SaveAnimalOffDisplayStatus_TestClosureUpdate_ExpectPersistsLink(
      animal_status_conn: sqlite3.Connection ) -> None:
   result = AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=False,
      closure_update_title=SAVANNA_RENO,
      closure_update_start=START_DATE )

   assert result is True

   row = animal_status_conn.execute(
      """   SELECT CLOSURE_UPDATE_TITLE, CLOSURE_UPDATE_START
            FROM AnimalStatus
            WHERE SPECIES = ?
               AND EXHIBIT = ?;
      """,
      ( SPECIES, EXHIBIT ) ).fetchone()

   assert tuple( row ) == ( SAVANNA_RENO, START_DATE )


def Test_FetchOffDisplayRecords_TestEmptyTable_ExpectNoRecords(
      animal_status_conn: sqlite3.Connection ) -> None:
   assert AnimalStatusProvider.fetch_off_display_records( animal_status_conn ) == []


def Test_FetchOffDisplayRecords_TestSeasonRow_ExpectRecord(
      animal_status_conn: sqlite3.Connection ) -> None:
   AnimalStatusProvider.save_animal_off_display_status(
      animal_status_conn,
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ MALE_HERD ],
      start_date=START_DATE,
      end_date=None,
      message=MESSAGE,
      is_off_display_for_season=True,
      closure_update_title=None,
      closure_update_start=None )

   assert AnimalStatusProvider.fetch_off_display_records( animal_status_conn ) == [
      AnimalOffDisplayRecord(
         species=SPECIES,
         is_off_display=True,
         start=START_DATE,
         end=None,
         off_for_season=True,
      ),
   ]
