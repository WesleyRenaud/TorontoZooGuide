from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.clear_itinerary_provider import ClearItineraryProvider
from api.itinerary.data_access.itinerary_provider import ItineraryProvider
from api.itinerary.data_access.itinerary_status_provider import ItineraryStatusProvider
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType


CLEAR_ITINERARY_SCHEMA = """
CREATE TABLE ItineraryDate (
   ITINERARY_DATE       TEXT,
   ARRIVAL_TIME         TEXT,
   DEPARTURE_TIME       TEXT
);

CREATE TABLE ItineraryExhibit (
   EXHIBIT              TEXT NOT NULL PRIMARY KEY
);

CREATE TABLE ItineraryAnimal (
   SPECIES                 TEXT NOT NULL,
   EXHIBIT                 TEXT NOT NULL,
   ENCLOSURE_NAME          TEXT,
   OLD_LIKELIHOOD          INTEGER,
   NEW_LIKELIHOOD          INTEGER,
   IS_ADDED                INTEGER NOT NULL DEFAULT 0,
   COVERED_BY_TALK         INTEGER NOT NULL DEFAULT 0,
   ADDED_BY_TRANSPORTATION INTEGER NOT NULL DEFAULT 0,
   START_TIME              TEXT,
   END_TIME                TEXT
);

CREATE TABLE ItineraryAttraction (
   ATTRACTION           TEXT NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT
);

CREATE TABLE ItineraryTransportation (
   TRANSPORTATION           TEXT NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER NOT NULL DEFAULT 0,
   START_TIME               TEXT,
   END_TIME                 TEXT
);

CREATE TABLE ItineraryTransportationLeg (
   TRANSPORTATION           TEXT NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER NOT NULL DEFAULT 0,
   FROM_STATION             TEXT NOT NULL,
   TO_STATION               TEXT NOT NULL,
   START_TIME               TEXT NOT NULL,
   END_TIME                 TEXT NOT NULL
);

CREATE TABLE ItineraryTransportationRouteMarker (
   TRANSPORTATION           TEXT NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER NOT NULL DEFAULT 0,
   SEQUENCE                 INTEGER NOT NULL,
   MARKER_ORDER             INTEGER NOT NULL,
   MARKER_ID                TEXT NOT NULL
);

CREATE TABLE ItineraryGuardiansTalk (
   TALK_NAME            TEXT NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT,
   IS_DELETED           INTEGER NOT NULL DEFAULT 0,
   LOCATION             TEXT NOT NULL,
   ENCLOSURE_NAME       TEXT
);

CREATE TABLE ItineraryWildEncounter (
   WILD_ENCOUNTER       TEXT NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT,
   IS_DELETED           INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE ItineraryEvent (
   EVENT_TYPE           TEXT NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT
);

CREATE TABLE ItineraryWalkRouteStop (
   STOP_SEQUENCE          INTEGER NOT NULL PRIMARY KEY,
   SCHEDULE_ITEM_KIND     TEXT NOT NULL,
   ITEM_KEY               TEXT NOT NULL,
   WALK_NODE_ID           TEXT NOT NULL
);

CREATE TABLE ItineraryWalkRoutePoint (
   POINT_SEQUENCE         INTEGER NOT NULL PRIMARY KEY,
   WALK_NODE_ID           TEXT NOT NULL,
   X                      REAL NOT NULL,
   Y                      REAL NOT NULL,
   X_PX                   REAL NOT NULL,
   Y_PX                   REAL NOT NULL
);

CREATE TABLE ItineraryWalkRouteLeg (
   LEG_SEQUENCE               INTEGER NOT NULL PRIMARY KEY,
   FROM_ITEM_KEY              TEXT NOT NULL,
   TO_ITEM_KEY                TEXT NOT NULL,
   FROM_SCHEDULE_ITEM_KIND    TEXT NOT NULL,
   TO_SCHEDULE_ITEM_KIND      TEXT NOT NULL,
   FROM_POINT_SEQUENCE        INTEGER NOT NULL,
   TO_POINT_SEQUENCE          INTEGER NOT NULL,
   TRAVEL_TIME_MINUTES        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE ItineraryStatus (
   STATUS             TEXT NOT NULL PRIMARY KEY,
   IS_SUPPRESSABLE    BOOL NOT NULL
);

CREATE TABLE ItineraryStatusSuppression (
   STATUS             TEXT NOT NULL PRIMARY KEY,
   IS_SUPPRESSED      BOOL NOT NULL DEFAULT 0
);

CREATE TABLE TransportationAnimal (
   TRANSPORTATION      TEXT        NOT NULL,
   FROM_STATION        TEXT        NOT NULL,
   TO_STATION          TEXT        NOT NULL,
   SPECIES             TEXT        NOT NULL,
   EXHIBIT             TEXT        NOT NULL,
   ENCLOSURE_NAME      TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT, ENCLOSURE_NAME )
);
"""

ITINERARY_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )
LION_SPECIES = TestPlaces.animals.AFRICAN_LION
LION_EXHIBIT = TestPlaces.exhibits.AFRICA_SAVANNA
SUPPRESSABLE_STATUS = ItineraryErrorType.ARRIVAL_DEPARTURE_TOO_CLOSE


@pytest.fixture
def clear_itinerary_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( CLEAR_ITINERARY_SCHEMA )
   conn.execute(
      """   INSERT INTO ItineraryDate (
               ITINERARY_DATE,
               ARRIVAL_TIME,
               DEPARTURE_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ITINERARY_DATE, ARRIVAL_TIME, DEPARTURE_TIME ) )
   conn.execute(
      'INSERT INTO ItineraryAnimal ( SPECIES, EXHIBIT ) VALUES ( ?, ? );',
      ( LION_SPECIES, LION_EXHIBIT ) )
   conn.execute(
      """   INSERT INTO ItineraryStatus (
               STATUS,
               IS_SUPPRESSABLE
            )
            VALUES ( ?, 1 );
      """,
      ( SUPPRESSABLE_STATUS.value, ) )
   conn.commit()

   yield conn

   conn.close()


def Test_ClearItinerary_TestSavedRows_ExpectTablesCleared(
      clear_itinerary_conn: sqlite3.Connection ) -> None:
   status = SUPPRESSABLE_STATUS
   ItineraryStatusProvider.suppress_itinerary_status(
      clear_itinerary_conn,
      status )

   cleared = ClearItineraryProvider.clear_itinerary( clear_itinerary_conn )
   date_count = clear_itinerary_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryDate;' ).fetchone()
   animal_count = clear_itinerary_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryAnimal;' ).fetchone()
   is_suppressed = ItineraryStatusProvider.is_itinerary_error_suppressed(
      clear_itinerary_conn,
      status )

   assert cleared
   assert date_count is not None
   assert date_count[ 'COUNT' ] == 0
   assert animal_count is not None
   assert animal_count[ 'COUNT' ] == 0
   assert is_suppressed


def Test_ClearItinerary_TestSavedRows_ExpectProviderReadsEmpty(
      clear_itinerary_conn: sqlite3.Connection ) -> None:
   cleared = ClearItineraryProvider.clear_itinerary( clear_itinerary_conn )
   itinerary_date = ItineraryProvider.fetch_itinerary_date( clear_itinerary_conn )
   saved = ItineraryProvider.fetch_saved_itinerary( clear_itinerary_conn )

   assert cleared
   assert itinerary_date is None
   assert saved.is_empty()
   assert saved.animal_rows == []
   assert saved.attraction_rows == []
   assert saved.guardians_talk_rows == []
   assert saved.wild_encounter_rows == []


def Test_ClearItinerary_TestTransportationAnimal_ExpectRemovedWhenTransportationCleared(
      clear_itinerary_conn: sqlite3.Connection ) -> None:
   species = TestPlaces.animals.MASAI_GIRAFFE
   exhibit = LION_EXHIBIT
   added_by_transportation = 1
   clear_itinerary_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ADDED_BY_TRANSPORTATION
            )
            VALUES ( ?, ?, ? );
      """,
      ( species, exhibit, added_by_transportation ) )
   clear_itinerary_conn.commit()

   cleared = ClearItineraryProvider.clear_itinerary( clear_itinerary_conn )
   itinerary_date = ItineraryProvider.fetch_itinerary_date( clear_itinerary_conn )
   rows = clear_itinerary_conn.execute(
      """   SELECT SPECIES, ADDED_BY_TRANSPORTATION
            FROM ItineraryAnimal
            ORDER BY SPECIES;
      """ ).fetchall()

   assert cleared
   assert itinerary_date is None
   assert rows == []
