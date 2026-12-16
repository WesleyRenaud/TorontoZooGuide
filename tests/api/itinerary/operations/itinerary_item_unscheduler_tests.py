from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.operations.itinerary_item_schedule_change_committer import ItineraryItemScheduleChangeCommitter
from api.itinerary.operations.itinerary_item_unscheduler import ItineraryItemUnscheduler
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.transportation_schedule_item_key import TransportationScheduleItemKey
from api.itinerary.wild_encounter_schedule_item_key import WildEncounterScheduleItemKey
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItineraryEventType
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
LION_TALK = TestPlaces.animals.AFRICAN_LION
STATION_A = 'Station A'
STATION_B = 'Station B'
STATION_C = 'Station C'
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_11_45_AM = DateValues.display_time_string( time( 11, 45 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
ZOOMOBILE_ATTRACTION_START = DateValues.display_time_string( time( 11, 0 ) )
ZOOMOBILE_ATTRACTION_END = DateValues.add_minutes_to_time( ZOOMOBILE_ATTRACTION_START, 30 )
ZOOMOBILE_TRANSIT_END = DateValues.display_time_string( time( 12, 0 ) )

class TransitLeg( NamedTuple ):
   from_station: str
   to_station: str
   start_time: str
   end_time: str


UNSCHEDULER_SCHEMA = """
CREATE TABLE ItineraryAnimal (
   SPECIES                 TEXT        NOT NULL,
   EXHIBIT                 TEXT        NOT NULL,
   ENCLOSURE_NAME          TEXT,
   OLD_LIKELIHOOD          INTEGER,
   NEW_LIKELIHOOD          INTEGER,
   IS_ADDED                INTEGER     NOT NULL DEFAULT 0,
   COVERED_BY_TALK         INTEGER     NOT NULL DEFAULT 0,
   ADDED_BY_TRANSPORTATION INTEGER     NOT NULL DEFAULT 0,
   START_TIME              TEXT,
   END_TIME                TEXT
);

CREATE TABLE ItineraryAttraction (
   ATTRACTION           TEXT        NOT NULL PRIMARY KEY,
   OLD_LIKELIHOOD       INTEGER,
   NEW_LIKELIHOOD       INTEGER,
   START_TIME           TEXT,
   END_TIME             TEXT
);

CREATE TABLE ItineraryEvent (
   EVENT_TYPE           TEXT        NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT
);

CREATE TABLE ItineraryTransportation (
   TRANSPORTATION           TEXT        NOT NULL,
   OLD_LIKELIHOOD           INTEGER,
   NEW_LIKELIHOOD           INTEGER,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   START_TIME               TEXT,
   END_TIME                 TEXT,
   ROUTE                    TEXT,
   BULK_TRANSIT_EVALUATED   INTEGER     NOT NULL DEFAULT 0
);

CREATE TABLE ItineraryTransportationLeg (
   TRANSPORTATION           TEXT        NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   FROM_STATION             TEXT        NOT NULL,
   TO_STATION               TEXT        NOT NULL,
   START_TIME               TEXT        NOT NULL,
   END_TIME                 TEXT        NOT NULL
);

CREATE TABLE ItineraryTransportationRouteMarker (
   TRANSPORTATION           TEXT        NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   SEQUENCE                 INTEGER     NOT NULL,
   MARKER_ORDER             INTEGER     NOT NULL,
   MARKER_ID                TEXT        NOT NULL
);

CREATE TABLE ItineraryGuardiansTalk (
   TALK_NAME            TEXT        NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT,
   IS_DELETED           INTEGER     NOT NULL DEFAULT 0,
   LOCATION             TEXT NOT NULL,
   ENCLOSURE_NAME       TEXT
);

CREATE TABLE ItineraryWildEncounter (
   WILD_ENCOUNTER       TEXT        NOT NULL,
   START_TIME           TEXT        NOT NULL,
   END_TIME             TEXT,
   IS_DELETED           INTEGER     NOT NULL DEFAULT 0,
   PRIMARY KEY ( WILD_ENCOUNTER, START_TIME )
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

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
ZOOMOBILE_TRANSIT_START = ZOOMOBILE_ATTRACTION_END
ZOOMOBILE_TRANSIT_ROUTE = 'zoomobile-route'
LION_KEY = ViewingSpotNameKey(
   species=LION_TALK,
   exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
)
RHINO_ENCOUNTER = 'White Rhinoceros'


def _insert_zoomobile_transportation_rows( conn: sqlite3.Connection ) -> None:
   conn.execute(
      """   INSERT INTO ItineraryTransportation (
               TRANSPORTATION,
               OLD_LIKELIHOOD,
               NEW_LIKELIHOOD,
               ADDED_AS_ATTRACTION,
               START_TIME,
               END_TIME,
               ROUTE,
               BULK_TRANSIT_EVALUATED
            )
            VALUES ( ?, NULL, 3, 1, ?, ?, NULL, 0 );
      """,
      ( TransportationName.ZOOMOBILE, ZOOMOBILE_ATTRACTION_START, ZOOMOBILE_ATTRACTION_END ) )
   conn.execute(
      """   INSERT INTO ItineraryTransportation (
               TRANSPORTATION,
               OLD_LIKELIHOOD,
               NEW_LIKELIHOOD,
               ADDED_AS_ATTRACTION,
               START_TIME,
               END_TIME,
               ROUTE,
               BULK_TRANSIT_EVALUATED
            )
            VALUES ( ?, NULL, 3, 0, ?, ?, ?, 1 );
      """,
      (
         TransportationName.ZOOMOBILE,
         ZOOMOBILE_TRANSIT_START,
         ZOOMOBILE_TRANSIT_END,
         ZOOMOBILE_TRANSIT_ROUTE,
      ) )
   conn.execute(
      """   INSERT INTO ItineraryTransportationLeg (
               TRANSPORTATION,
               ADDED_AS_ATTRACTION,
               FROM_STATION,
               TO_STATION,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, 0, ?, ?, ?, ? );
      """,
      ( TransportationName.ZOOMOBILE, STATION_A, STATION_B, ZOOMOBILE_ATTRACTION_END, TIME_11_45_AM ) )
   conn.execute(
      """   INSERT INTO ItineraryTransportationLeg (
               TRANSPORTATION,
               ADDED_AS_ATTRACTION,
               FROM_STATION,
               TO_STATION,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, 0, ?, ?, ?, ? );
      """,
      ( TransportationName.ZOOMOBILE, STATION_B, STATION_C, TIME_11_45_AM, ZOOMOBILE_TRANSIT_END ) )
   conn.commit()


def _zoomobile_saved_itinerary() -> SavedItinerary:
   return SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      transportation_rows=(
         ItineraryTransportationRecord(
            transportation=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=True,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END,
         ),
         ItineraryTransportationRecord(
            transportation=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time=ZOOMOBILE_TRANSIT_START,
            end_time=ZOOMOBILE_TRANSIT_END,
            route=ZOOMOBILE_TRANSIT_ROUTE,
            bulk_transit_evaluated=True,
            legs=[
               ItineraryTransportationLeg(
                  transportation=TransportationName.ZOOMOBILE,
                  added_as_attraction=False,
                  from_station=STATION_A,
                  to_station=STATION_B,
                  start_time=ZOOMOBILE_ATTRACTION_END,
                  end_time=TIME_11_45_AM,
               ),
               ItineraryTransportationLeg(
                  transportation=TransportationName.ZOOMOBILE,
                  added_as_attraction=False,
                  from_station=STATION_B,
                  to_station=STATION_C,
                  start_time=TIME_11_45_AM,
                  end_time=ZOOMOBILE_TRANSIT_END,
               ),
            ],
         ),
      ),
   )


def _fetch_transportation_row(
      conn: sqlite3.Connection,
      *,
      added_as_attraction: bool ) -> sqlite3.Row:
   row = conn.execute(
      """   SELECT
               START_TIME,
               END_TIME,
               ROUTE,
               BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = ?;
      """,
      ( TransportationName.ZOOMOBILE, added_as_attraction ),
   ).fetchone()

   assert row is not None
   return row


def _fetch_transit_legs( conn: sqlite3.Connection ) -> list[ TransitLeg ]:
   rows = conn.execute(
      """   SELECT FROM_STATION, TO_STATION, START_TIME, END_TIME
            FROM ItineraryTransportationLeg
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 0
            ORDER BY START_TIME;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchall()

   return [
      TransitLeg(
         row[ 'FROM_STATION' ],
         row[ 'TO_STATION' ],
         row[ 'START_TIME' ],
         row[ 'END_TIME' ],
      )
      for row in rows
   ]


@pytest.fixture
def unscheduler_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( UNSCHEDULER_SCHEMA )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( LION_KEY.species, LION_KEY.exhibit, TIME_10_00_AM, DateValues.display_time_string( time( 10, 8 ) ) ) )
   conn.execute(
      """   INSERT INTO ItineraryAttraction (
               ATTRACTION,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( CAROUSEL, ZOOMOBILE_ATTRACTION_START, DateValues.display_time_string( time( 11, 20 ) ) ) )
   conn.execute(
      """   INSERT INTO ItineraryEvent (
               EVENT_TYPE,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ItineraryEventType.LUNCH.value, ZOOMOBILE_TRANSIT_END, DateValues.display_time_string( time( 12, 40 ) ) ) )
   conn.commit()

   yield conn

   conn.close()


@pytest.fixture
def guardians_talk_unscheduler_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( UNSCHEDULER_SCHEMA )
   conn.execute(
      """INSERT INTO ItineraryGuardiansTalk ( TALK_NAME, LOCATION, ENCLOSURE_NAME, START_TIME, END_TIME )
         VALUES ( ?, '', NULL, ?, ? );""",
      ( LION_TALK, TIME_10_00_AM, DateValues.display_time_string( time( 10, 30 ) ) ) )
   conn.commit()
   yield conn
   conn.close()


@pytest.fixture
def wild_encounter_unscheduler_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( UNSCHEDULER_SCHEMA )
   conn.execute(
      """INSERT INTO ItineraryWildEncounter ( WILD_ENCOUNTER, START_TIME, END_TIME )
         VALUES ( ?, ?, ? );""",
      ( RHINO_ENCOUNTER, TIME_1_00_PM, DateValues.display_time_string( time( 13, 45 ) ) ) )
   conn.commit()
   yield conn
   conn.close()


@pytest.fixture
def zoomobile_unscheduler_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( UNSCHEDULER_SCHEMA )
   _insert_zoomobile_transportation_rows( conn )

   yield conn

   conn.close()


def Test_Apply_TestAnimalKey_ExpectClearedSchedule(
      unscheduler_conn: sqlite3.Connection ) -> None:
   cur = unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, LION_KEY )
   unscheduler_conn.commit()
   cur.close()
   row = unscheduler_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( LION_KEY.species, LION_KEY.exhibit ),
   ).fetchone()

   assert result is None
   assert row is not None
   assert row[ 'START_TIME' ] is None
   assert row[ 'END_TIME' ] is None


def Test_Apply_TestAttractionKey_ExpectClearedSchedule(
      unscheduler_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   key = AttractionScheduleItemKey( name=CAROUSEL )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_15,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
      ) )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_unscheduler.SavedItineraryScheduleItemRowFinder.find_saved_itinerary_schedule_item_row',
      lambda saved_itinerary, schedule_item_key: None )
   cur = unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, key )
   unscheduler_conn.commit()
   cur.close()
   row = unscheduler_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAttraction
            WHERE ATTRACTION = ?;
      """,
      ( key.name, ),
   ).fetchone()

   assert result is None
   assert row is not None
   assert row[ 'START_TIME' ] is None
   assert row[ 'END_TIME' ] is None


def Test_Apply_TestEventType_ExpectDeletedRow(
      unscheduler_conn: sqlite3.Connection ) -> None:
   cur = unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, ItineraryEventType.LUNCH )
   unscheduler_conn.commit()
   cur.close()
   count = unscheduler_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryEvent;' ).fetchone()

   assert result is None
   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_Apply_TestAttractionZoomobileKey_ExpectAttractionModeClearedTransitPreserved(
      zoomobile_unscheduler_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: _zoomobile_saved_itinerary() )
   transit_legs_before = _fetch_transit_legs( zoomobile_unscheduler_conn )
   cur = zoomobile_unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply(
      cur,
      AttractionScheduleItemKey( name=TransportationName.ZOOMOBILE ) )
   zoomobile_unscheduler_conn.commit()
   cur.close()
   attraction_row = _fetch_transportation_row(
      zoomobile_unscheduler_conn,
      added_as_attraction=True )
   transit_row = _fetch_transportation_row(
      zoomobile_unscheduler_conn,
      added_as_attraction=False )

   assert result is None
   assert attraction_row[ 'START_TIME' ] is None
   assert attraction_row[ 'END_TIME' ] is None
   assert transit_row[ 'START_TIME' ] == ZOOMOBILE_TRANSIT_START
   assert transit_row[ 'END_TIME' ] == ZOOMOBILE_TRANSIT_END
   assert transit_row[ 'ROUTE' ] == ZOOMOBILE_TRANSIT_ROUTE
   assert transit_row[ 'BULK_TRANSIT_EVALUATED' ] == 1
   assert _fetch_transit_legs( zoomobile_unscheduler_conn ) == transit_legs_before


def Test_Apply_TestTransportationAttractionModeKey_ExpectAttractionModeClearedTransitPreserved(
      zoomobile_unscheduler_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: _zoomobile_saved_itinerary() )
   transit_legs_before = _fetch_transit_legs( zoomobile_unscheduler_conn )
   cur = zoomobile_unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, key )
   zoomobile_unscheduler_conn.commit()
   cur.close()
   attraction_row = _fetch_transportation_row(
      zoomobile_unscheduler_conn,
      added_as_attraction=key.added_as_attraction )
   transit_row = _fetch_transportation_row(
      zoomobile_unscheduler_conn,
      added_as_attraction=False )

   assert result is None
   assert attraction_row[ 'START_TIME' ] is None
   assert attraction_row[ 'END_TIME' ] is None
   assert transit_row[ 'START_TIME' ] == ZOOMOBILE_TRANSIT_START
   assert transit_row[ 'END_TIME' ] == ZOOMOBILE_TRANSIT_END
   assert transit_row[ 'ROUTE' ] == ZOOMOBILE_TRANSIT_ROUTE
   assert transit_row[ 'BULK_TRANSIT_EVALUATED' ] == 1
   assert _fetch_transit_legs( zoomobile_unscheduler_conn ) == transit_legs_before


def Test_Apply_TestGuardiansTalkKey_ExpectDeletedRow(
      guardians_talk_unscheduler_conn: sqlite3.Connection ) -> None:
   key = GuardiansTalkScheduleItemKey( name=LION_TALK, start_time=TIME_10_00_AM )
   cur = guardians_talk_unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, key )
   guardians_talk_unscheduler_conn.commit()
   cur.close()
   count = guardians_talk_unscheduler_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryGuardiansTalk;' ).fetchone()

   assert result is None
   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_Apply_TestWildEncounterKey_ExpectDeletedRow(
      wild_encounter_unscheduler_conn: sqlite3.Connection ) -> None:
   key = WildEncounterScheduleItemKey( name=RHINO_ENCOUNTER, start_time=TIME_1_00_PM )
   cur = wild_encounter_unscheduler_conn.cursor()

   result = ItineraryItemUnscheduler.apply( cur, key )
   wild_encounter_unscheduler_conn.commit()
   cur.close()
   count = wild_encounter_unscheduler_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryWildEncounter;' ).fetchone()

   assert result is None
   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_Unschedule_TestAnimalKey_ExpectCommitResult(
      unscheduler_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   expected = ItinerarySaveResult(
      status=ItineraryErrorType.SUCCESS,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )
   monkeypatch.setattr(
      ItineraryItemScheduleChangeCommitter,
      'commit',
      lambda conn, key, apply: expected )

   result = ItineraryItemUnscheduler.unschedule( unscheduler_conn, LION_KEY )

   assert result == expected
