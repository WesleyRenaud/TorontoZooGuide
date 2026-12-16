from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.remove_itinerary_item_provider import RemoveItineraryItemProvider
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.operations.itinerary_item_remover import ItineraryItemRemover
from api.itinerary.operations.itinerary_item_schedule_change_committer import ItineraryItemScheduleChangeCommitter
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.scheduling.bulk.bulk_schedule_itinerary_runner import BulkScheduleItineraryRunner
from api.itinerary.scheduling.bulk.bulk_schedule_stop_selector import BulkScheduleStopSelector
from api.itinerary.transportation_schedule_item_key import TransportationScheduleItemKey
from api.itinerary.wild_encounter_schedule_item_key import WildEncounterScheduleItemKey
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItineraryEventType
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
STATION_A = 'Station A'
STATION_B = 'Station B'
STATION_C = 'Station C'
TIME_11_45_AM = DateValues.display_time_string( time( 11, 45 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
ZOOMOBILE_ATTRACTION_START = DateValues.display_time_string( time( 11, 0 ) )
ZOOMOBILE_ATTRACTION_END = DateValues.add_minutes_to_time( ZOOMOBILE_ATTRACTION_START, 30 )
ZOOMOBILE_TRANSIT_END = DateValues.display_time_string( time( 12, 0 ) )

class TransitStations( NamedTuple ):
   from_station: str
   to_station: str


class AnimalDelete( NamedTuple ):
   species: str
   exhibit: str
   enclosure_name: str | None


ZOOMOBILE_TRANSIT_START = ZOOMOBILE_ATTRACTION_END
ZOOMOBILE_TRANSIT_ROUTE = 'zoomobile-route'
SUCCESS_RESULT = ItinerarySaveResult(
   status=ItineraryErrorType.SUCCESS,
   reasons=[],
   itinerary=ItineraryBuilder.empty() )
REMOVER_TRANSPORTATION_SCHEMA = """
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


def _fetch_transit_legs( conn: sqlite3.Connection ) -> list[ TransitStations ]:
   rows = conn.execute(
      """   SELECT FROM_STATION, TO_STATION
            FROM ItineraryTransportationLeg
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 0
            ORDER BY START_TIME;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchall()

   return [
      TransitStations( row[ 'FROM_STATION' ], row[ 'TO_STATION' ] )
      for row in rows
   ]


@pytest.fixture
def remover_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


@pytest.fixture
def zoomobile_remover_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( REMOVER_TRANSPORTATION_SCHEMA )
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

   yield conn

   conn.close()


def Test_IsTransitModeTransportationKey_TestTransitRow_ExpectTrue() -> None:
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False )

   is_transit = ItineraryItemRemover.is_transit_mode_transportation_key( key )

   assert is_transit is True


def Test_IsTransitModeTransportationKey_TestAttractionRow_ExpectFalse() -> None:
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True )

   is_transit = ItineraryItemRemover.is_transit_mode_transportation_key( key )

   assert is_transit is False


def Test_RemoveTransitTransportationAndReschedule_TestNoStops_ExpectSyncCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   sync_label = 'sync'
   clear_label = 'clear'
   calls: list[ str ] = []
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: object() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      ItineraryItemRemover,
      'apply',
      lambda cur, schedule_item_key: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.BulkScheduleStopSelector.stops_matching_previous',
      lambda saved_before, saved_after: [] )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ScheduledEndpointVisitTimesSyncer.sync_if_complete',
      lambda conn, itinerary: calls.append( sync_label ) )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete',
      lambda conn, *, previous_itinerary, current_itinerary: calls.append( clear_label ) )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItinerarySaveResultBuilder.persist_walk_route',
      lambda conn, **context: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItinerarySaveResultBuilder.success_result',
      lambda conn, **context: SUCCESS_RESULT )

   result = ItineraryItemRemover.remove_transit_transportation_and_reschedule(
      remover_conn,
      key )

   assert result.status == SUCCESS_RESULT.status
   assert calls == [ sync_label, clear_label ]


def Test_RemoveTransitTransportationAndReschedule_TestStopsPresent_ExpectBulkRunnerCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}
   stops_to_schedule = [
      ItineraryAnimalRecord(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=DateValues.display_time_string( time( 10, 0 ) ),
         end_time=DateValues.display_time_string( time( 10, 8 ) ),
      ),
   ]
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_15,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
      ) )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      ItineraryItemRemover,
      'apply',
      lambda cur, schedule_item_key: None )
   monkeypatch.setattr(
      BulkScheduleStopSelector,
      'stops_matching_previous',
      lambda saved_itinerary_before, saved_itinerary_after: stops_to_schedule )
   monkeypatch.setattr(
      BulkScheduleItineraryRunner,
      'run',
      lambda conn, *, stops_to_schedule, **context: (
         captured.__setitem__( 'stops_to_schedule', stops_to_schedule )
         or SUCCESS_RESULT ) )

   result = ItineraryItemRemover.remove_transit_transportation_and_reschedule(
      remover_conn,
      key )

   assert result.status == SUCCESS_RESULT.status
   assert captured[ 'stops_to_schedule' ] == stops_to_schedule


def Test_Apply_TestAttractionZoomobileKey_ExpectAttractionModeDeletedTransitPreserved(
      zoomobile_remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: _zoomobile_saved_itinerary() )
   transit_legs_before = _fetch_transit_legs( zoomobile_remover_conn )
   cur = zoomobile_remover_conn.cursor()

   result = ItineraryItemRemover.apply(
      cur,
      AttractionScheduleItemKey( name=TransportationName.ZOOMOBILE ) )
   zoomobile_remover_conn.commit()
   cur.close()
   attraction_count = zoomobile_remover_conn.execute(
      """   SELECT COUNT(*) AS COUNT
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchone()
   transit_row = zoomobile_remover_conn.execute(
      """   SELECT START_TIME, END_TIME, ROUTE, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 0;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchone()

   assert result is None
   assert attraction_count is not None
   assert attraction_count[ 'COUNT' ] == 0
   assert transit_row is not None
   assert transit_row[ 'START_TIME' ] == ZOOMOBILE_TRANSIT_START
   assert transit_row[ 'END_TIME' ] == ZOOMOBILE_TRANSIT_END
   assert transit_row[ 'ROUTE' ] == ZOOMOBILE_TRANSIT_ROUTE
   assert transit_row[ 'BULK_TRANSIT_EVALUATED' ] == 1
   assert _fetch_transit_legs( zoomobile_remover_conn ) == transit_legs_before


def Test_Apply_TestTransportationTransitModeKey_ExpectAttractionRolePreserved(
      zoomobile_remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False )
   remaining_attraction = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: _zoomobile_saved_itinerary() )
   cur = zoomobile_remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, key )
   zoomobile_remover_conn.commit()
   cur.close()
   rows = zoomobile_remover_conn.execute(
      """   SELECT TRANSPORTATION, ADDED_AS_ATTRACTION
            FROM ItineraryTransportation
            ORDER BY ADDED_AS_ATTRACTION;
      """,
   ).fetchall()

   assert result is None
   assert [
      ( row[ 'TRANSPORTATION' ], row[ 'ADDED_AS_ATTRACTION' ] )
      for row in rows
   ] == [
      ( remaining_attraction.name, int( remaining_attraction.added_as_attraction ) ),
   ]


def Test_Apply_TestAnimalKey_ExpectDeleteAnimalCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ AnimalDelete ] = []
   key = ViewingSpotNameKey(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )
   monkeypatch.setattr(
      RemoveItineraryItemProvider,
      'delete_itinerary_animal',
      lambda cur, *, species, exhibit, enclosure_name: calls.append(
         AnimalDelete( species, exhibit, enclosure_name ) ) )
   cur = remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, key )
   cur.close()

   assert result is None
   assert calls == [ AnimalDelete( key.species, key.exhibit, key.enclosure_name ) ]


def Test_Apply_TestGuardiansTalkKey_ExpectDeleteTalkCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []
   key = GuardiansTalkScheduleItemKey(
      name='Zebra Talk',
      start_time=ZOOMOBILE_ATTRACTION_START,
      end_time=ZOOMOBILE_ATTRACTION_END )
   monkeypatch.setattr(
      RemoveItineraryItemProvider,
      'delete_itinerary_guardians_talk',
      lambda cur, *, talk_name, enclosure_name=None: calls.append( talk_name ) )
   cur = remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, key )
   cur.close()

   assert result is None
   assert calls == [ key.name ]


def Test_Apply_TestWildEncounterKey_ExpectDeleteEncounterCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []
   key = WildEncounterScheduleItemKey(
      name='Penguin Encounter',
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
      end_time=DateValues.display_time_string( time( 14, 20 ) ) )
   monkeypatch.setattr(
      RemoveItineraryItemProvider,
      'delete_itinerary_wild_encounter',
      lambda cur, *, wild_encounter: calls.append( wild_encounter ) )
   cur = remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, key )
   cur.close()

   assert result is None
   assert calls == [ key.name ]


def Test_Apply_TestEventKey_ExpectDeleteEventCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ ItineraryEventType ] = []
   event_type = ItineraryEventType.LUNCH
   monkeypatch.setattr(
      RemoveItineraryItemProvider,
      'delete_itinerary_event',
      lambda cur, *, event_type: calls.append( event_type ) )
   cur = remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, event_type )
   cur.close()

   assert result is None
   assert calls == [ event_type ]


def Test_Apply_TestPlainAttractionKey_ExpectDeleteAttractionCalled(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []
   key = AttractionScheduleItemKey( name=CONSERVATION_CAROUSEL )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_remover.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_15,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM ) )
   monkeypatch.setattr(
      RemoveItineraryItemProvider,
      'delete_itinerary_attraction',
      lambda cur, *, name: calls.append( name ) )
   cur = remover_conn.cursor()

   result = ItineraryItemRemover.apply( cur, key )
   cur.close()

   assert result is None
   assert calls == [ key.name ]


def Test_Remove_TestTransitKey_ExpectTransitReschedulePath(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   called: list[ TransportationScheduleItemKey ] = []
   key = TransportationScheduleItemKey(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False )
   monkeypatch.setattr(
      ItineraryItemRemover,
      'remove_transit_transportation_and_reschedule',
      lambda conn, schedule_item_key: (
         called.append( schedule_item_key )
         or SUCCESS_RESULT ) )

   result = ItineraryItemRemover.remove( remover_conn, key )

   assert result.status == SUCCESS_RESULT.status
   assert called == [ key ]


def Test_Remove_TestNonTransitKey_ExpectCommitterPath(
      remover_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ AttractionScheduleItemKey ] = []
   key = AttractionScheduleItemKey( name=CONSERVATION_CAROUSEL )
   monkeypatch.setattr(
      ItineraryItemScheduleChangeCommitter,
      'commit',
      lambda conn, schedule_item_key, apply_fn: (
         calls.append( schedule_item_key )
         or SUCCESS_RESULT ) )

   result = ItineraryItemRemover.remove( remover_conn, key )

   assert result.status == SUCCESS_RESULT.status
   assert calls == [ key ]
