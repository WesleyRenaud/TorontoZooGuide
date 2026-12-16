from __future__ import annotations

from dataclasses import replace
from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.save_itinerary_provider import SaveItineraryProvider
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.models.animal_diff import AnimalDiff
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.itinerary_event import ItineraryEvent
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.models.transportation_diff import TransportationDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryEventType
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName

MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )
TIME_11_45_AM = DateValues.display_time_string( time( 11, 45 ) )
TIME_12_00 = DateValues.time_key_string( time( 12, 0 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )

KANGAROO = 'Kangaroo'
KANGAROO_ENCOUNTER_TIME = DateValues.display_time_string( time( 15, 30 ) )
KANGAROO_DURATION_MINUTES = 45
KANGAROO_END_TIME = DateValues.add_minutes_to_time(
   KANGAROO_ENCOUNTER_TIME,
   KANGAROO_DURATION_MINUTES )
VISIT_DATE = date( 2026, 6, 15 )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )
AFRICA = 'Africa'
AMERICAS = 'Americas'
CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
LION = TestPlaces.animals.AFRICAN_LION
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
SAVE_PROVIDER_SCHEMA = """
CREATE TABLE ItineraryDate (
   ITINERARY_DATE       TEXT,
   ARRIVAL_TIME         TEXT,
   DEPARTURE_TIME       TEXT
);

CREATE TABLE ItineraryExhibit (
   EXHIBIT              TEXT NOT NULL PRIMARY KEY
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
   END_TIME                TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT, ENCLOSURE_NAME )
);

CREATE TABLE ItineraryAttraction (
   ATTRACTION           TEXT        NOT NULL PRIMARY KEY,
   OLD_LIKELIHOOD       INTEGER,
   NEW_LIKELIHOOD       INTEGER,
   START_TIME           TEXT,
   END_TIME             TEXT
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
   WILD_ENCOUNTER       TEXT        NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT,
   IS_DELETED           INTEGER     NOT NULL DEFAULT 0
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

CREATE TABLE ItineraryEvent (
   EVENT_TYPE           TEXT        NOT NULL PRIMARY KEY,
   START_TIME           TEXT,
   END_TIME             TEXT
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


@pytest.fixture
def save_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( SAVE_PROVIDER_SCHEMA )
   conn.commit()

   yield conn

   conn.close()


def _empty_validated() -> ValidatedItinerary:
   return ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
   )


def Test_SaveItineraryWildEncounters_Test24HourStartTime_ExpectDisplayFormat(
      save_provider_conn: sqlite3.Connection ) -> None:
   encounter_name = TestPlaces.animals.GRIZZLY_BEAR
   start_time = DateValues.time_key_string( time( 13, 0 ) )
   duration_minutes = 45
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   wild_encounters = [
      WildEncounterDiff(
         name=encounter_name,
         is_deleted=False,
         start_time=start_time,
         end_time=end_time,
         meeting_spot=TestPlaces.exhibits.AMERICAS_PAVILION,
         link='https://example.com/grizzly' ),
   ]
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_wild_encounters( cur, wild_encounters )
   save_provider_conn.commit()
   cur.close()
   encounter = save_provider_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryWildEncounter
            WHERE WILD_ENCOUNTER = ?;
      """,
      ( encounter_name, ) ).fetchone()

   assert encounter is not None
   assert dict( encounter ) == {
      'START_TIME': DateValues.normalize_itinerary_schedule_time( start_time ),
      'END_TIME': DateValues.normalize_itinerary_schedule_time( end_time ),
   }


def Test_SaveItineraryGuardiansTalks_TestScheduledTalk_ExpectDisplayFormat(
      save_provider_conn: sqlite3.Connection ) -> None:
   talk_name = LION
   start_time = TIME_10_00
   duration_minutes = 30
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   guardians_talks = [
      GuardiansTalkDiff(
         name=talk_name,
         is_deleted=False,
         start_time=start_time,
         end_time=end_time ),
   ]
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_guardians_talks( cur, guardians_talks )
   save_provider_conn.commit()
   cur.close()
   talk = save_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, IS_DELETED
            FROM ItineraryGuardiansTalk
            WHERE TALK_NAME = ?;
      """,
      ( talk_name, ) ).fetchone()

   assert talk is not None
   assert dict( talk ) == {
      'START_TIME': DateValues.normalize_itinerary_schedule_time( start_time ),
      'END_TIME': DateValues.normalize_itinerary_schedule_time(
         end_time ),
      'IS_DELETED': 0,
   }


def Test_SaveItineraryWildEncounters_TestKangarooAt330Pm_ExpectPersistedActiveRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   wild_encounters = [
      WildEncounterDiff(
         name=KANGAROO,
         is_deleted=False,
         start_time=KANGAROO_ENCOUNTER_TIME,
         end_time=KANGAROO_END_TIME,
         meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
         link='https://example.test/kangaroo' ),
   ]
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_wild_encounters( cur, wild_encounters )
   save_provider_conn.commit()
   cur.close()

   encounter = save_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, IS_DELETED
            FROM ItineraryWildEncounter
            WHERE WILD_ENCOUNTER = ?;
      """,
      ( KANGAROO, ),
   ).fetchone()

   assert encounter is not None
   assert dict( encounter ) == {
      'START_TIME': KANGAROO_ENCOUNTER_TIME,
      'END_TIME': KANGAROO_END_TIME,
      'IS_DELETED': 0,
   }


def Test_SaveItineraryWildEncounters_TestScheduledEncounter_ExpectDisplayFormat(
      save_provider_conn: sqlite3.Connection ) -> None:
   encounter_name = TestPlaces.exhibits.AFRICAN_RAINFOREST
   start_time = DateValues.time_key_string( time( 14, 0 ) )
   duration_minutes = 45
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   wild_encounters = [
      WildEncounterDiff(
         name=encounter_name,
         is_deleted=False,
         start_time=start_time,
         end_time=end_time,
         meeting_spot='Rainforest Gate',
         link='african-rainforest' ),
   ]
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_wild_encounters( cur, wild_encounters )
   save_provider_conn.commit()
   cur.close()
   encounter = save_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, IS_DELETED
            FROM ItineraryWildEncounter
            WHERE WILD_ENCOUNTER = ?;
      """,
      ( encounter_name, ) ).fetchone()

   assert encounter is not None
   assert dict( encounter ) == {
      'START_TIME': DateValues.normalize_itinerary_schedule_time( start_time ),
      'END_TIME': DateValues.normalize_itinerary_schedule_time( end_time ),
      'IS_DELETED': 0,
   }


def Test_SaveItineraryTransportations_TestAttractionModeZoomobile_ExpectTransportationRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   transportations = [
      TransportationDiff(
         name=transportation,
         old_likelihood=None,
         new_likelihood=3,
         added_as_attraction=added_as_attraction ),
   ]
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_transportations( cur, transportations )
   save_provider_conn.commit()
   cur.close()
   row = save_provider_conn.execute(
      """   SELECT TRANSPORTATION, ADDED_AS_ATTRACTION
            FROM ItineraryTransportation;
      """
   ).fetchone()
   leg_count = save_provider_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryTransportationLeg;'
   ).fetchone()

   assert row is not None
   assert row[ 'TRANSPORTATION' ] == transportation
   assert row[ 'ADDED_AS_ATTRACTION' ] == int( added_as_attraction )
   assert leg_count is not None
   assert leg_count[ 'COUNT' ] == 0


def Test_SaveItineraryTransportations_TestBothModes_ExpectTwoRows(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_transportations(
      cur,
      [
         TransportationDiff(
            name=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=True ),
         TransportationDiff(
            name=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False ),
      ] )
   save_provider_conn.commit()
   cur.close()

   rows = save_provider_conn.execute(
      """   SELECT TRANSPORTATION, ADDED_AS_ATTRACTION
            FROM ItineraryTransportation
            ORDER BY ADDED_AS_ATTRACTION;
      """
   ).fetchall()

   assert [
      {
         'TRANSPORTATION': row[ 'TRANSPORTATION' ],
         'ADDED_AS_ATTRACTION': row[ 'ADDED_AS_ATTRACTION' ],
      }
      for row in rows
   ] == [
      { 'TRANSPORTATION': TransportationName.ZOOMOBILE, 'ADDED_AS_ATTRACTION': 0 },
      { 'TRANSPORTATION': TransportationName.ZOOMOBILE, 'ADDED_AS_ATTRACTION': 1 },
   ]


def Test_SaveItineraryDate_TestVisitWindow_ExpectPersistedRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_date(
      cur,
      VISIT_DATE,
      ARRIVAL_TIME,
      DEPARTURE_TIME )
   save_provider_conn.commit()
   cur.close()
   row = save_provider_conn.execute(
      """   SELECT ITINERARY_DATE, ARRIVAL_TIME, DEPARTURE_TIME
            FROM ItineraryDate;
      """
   ).fetchone()

   assert row is not None
   assert dict( row ) == {
      'ITINERARY_DATE': str( VISIT_DATE ),
      'ARRIVAL_TIME': ARRIVAL_TIME,
      'DEPARTURE_TIME': DEPARTURE_TIME,
   }


def Test_SaveItineraryAnimals_TestScheduledAnimal_ExpectPersistedRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   start_time = TIME_10_00
   duration_minutes = 8
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   is_added = True
   new_likelihood = 100
   animals = [
      AnimalDiff(
         species=LION,
         exhibit=SAVANNA,
         enclosure_name=enclosure_name,
         old_likelihood=None,
         new_likelihood=new_likelihood,
         is_added=is_added,
         covered_by_talk=False,
         start_time=start_time,
         end_time=end_time ),
   ]
   cur = save_provider_conn.cursor()

   SaveItineraryProvider.save_itinerary_animals( cur, animals )
   save_provider_conn.commit()
   cur.close()
   row = save_provider_conn.execute(
      """   SELECT SPECIES, EXHIBIT, ENCLOSURE_NAME, NEW_LIKELIHOOD,
                   IS_ADDED, COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal;
      """
   ).fetchone()

   assert row is not None
   assert dict( row ) == {
      'SPECIES': LION,
      'EXHIBIT': SAVANNA,
      'ENCLOSURE_NAME': enclosure_name,
      'NEW_LIKELIHOOD': new_likelihood,
      'IS_ADDED': int( is_added ),
      'COVERED_BY_TALK': 0,
      'START_TIME': DateValues.normalize_itinerary_schedule_time( start_time ),
      'END_TIME': end_time,
   }


def Test_SaveValidatedItinerary_TestExistingTransportationAnimal_ExpectPromotedToGuest(
      save_provider_conn: sqlite3.Connection ) -> None:
   species = MASAI_GIRAFFE
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   old_likelihood = 80
   new_likelihood = 65
   start_time = TIME_10_00
   duration_minutes = 8
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   save_provider_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               ADDED_BY_TRANSPORTATION
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      ( species, SAVANNA, enclosure_name, old_likelihood, 1 ) )
   save_provider_conn.commit()

   result = SaveItineraryProvider.save_validated_itinerary(
      save_provider_conn,
      VISIT_DATE,
      replace(
         _empty_validated(),
         animals=[
            AnimalDiff(
               species=species,
               exhibit=SAVANNA,
               enclosure_name=enclosure_name,
               old_likelihood=old_likelihood,
               new_likelihood=new_likelihood,
               is_added=True,
               covered_by_talk=False,
               start_time=start_time,
               end_time=end_time ),
         ],
      ) )
   row = save_provider_conn.execute(
      """   SELECT ADDED_BY_TRANSPORTATION, OLD_LIKELIHOOD, NEW_LIKELIHOOD,
                   IS_ADDED, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( species, SAVANNA, enclosure_name ),
   ).fetchone()

   assert result is True
   assert row is not None
   assert dict( row ) == {
      'ADDED_BY_TRANSPORTATION': 0,
      'OLD_LIKELIHOOD': old_likelihood,
      'NEW_LIKELIHOOD': new_likelihood,
      'IS_ADDED': 1,
      'START_TIME': DateValues.normalize_itinerary_schedule_time( start_time ),
      'END_TIME': end_time,
   }


def Test_SaveItineraryAnimals_TestUnrelatedTransportationAnimal_ExpectUnrelatedRowKept(
      save_provider_conn: sqlite3.Connection ) -> None:
   save_provider_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               ADDED_BY_TRANSPORTATION
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      ( MASAI_GIRAFFE, SAVANNA, TestPlaces.enclosures.OUTDOOR, 80, 1 ) )
   save_provider_conn.commit()

   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_animals(
      cur,
      [
         AnimalDiff(
            species=LION,
            exhibit=SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100,
            is_added=True,
            covered_by_talk=False,
            start_time=TIME_10_00,
            end_time=DateValues.add_minutes_to_time( TIME_10_00, 8 ) ),
      ] )
   save_provider_conn.commit()
   cur.close()

   giraffe_row = save_provider_conn.execute(
      """   SELECT ADDED_BY_TRANSPORTATION
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( MASAI_GIRAFFE, SAVANNA, TestPlaces.enclosures.OUTDOOR ),
   ).fetchone()

   lion_row = save_provider_conn.execute(
      """   SELECT SPECIES, ADDED_BY_TRANSPORTATION
            FROM ItineraryAnimal
            WHERE SPECIES = ?;
      """,
      ( LION, ),
   ).fetchone()

   assert giraffe_row is not None
   assert dict( giraffe_row ) == { 'ADDED_BY_TRANSPORTATION': 1 }
   assert lion_row is not None
   assert dict( lion_row ) == {
      'SPECIES': LION,
      'ADDED_BY_TRANSPORTATION': 0,
   }


def Test_SaveItineraryAnimals_TestEmptyList_ExpectNoRows(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_animals( cur, [] )
   save_provider_conn.commit()
   cur.close()

   count = save_provider_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryAnimal;'
   ).fetchone()

   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_SaveItineraryAttractions_TestScheduledAttraction_ExpectPersistedRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_attractions(
      cur,
      [
         AttractionDiff(
            name=CAROUSEL,
            old_likelihood=None,
            new_likelihood=3,
            start_time=TIME_11_00,
            end_time=DateValues.add_minutes_to_time( TIME_11_00, 15 ) ),
      ] )
   save_provider_conn.commit()
   cur.close()

   row = save_provider_conn.execute(
      """   SELECT ATTRACTION, NEW_LIKELIHOOD, START_TIME, END_TIME
            FROM ItineraryAttraction;
      """
   ).fetchone()

   assert row is not None
   assert dict( row ) == {
      'ATTRACTION': CAROUSEL,
      'NEW_LIKELIHOOD': 3,
      'START_TIME': DateValues.normalize_itinerary_schedule_time( TIME_11_00 ),
      'END_TIME': DateValues.add_minutes_to_time( TIME_11_00, 15 ),
   }


def Test_SaveItineraryTransportations_TestLegsAndMarkers_ExpectPersistedChildren(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_transportations(
      cur,
      [
         TransportationDiff(
            name=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time=TIME_11_30_AM,
            end_time=TIME_12_00_PM,
            route='summer',
            bulk_transit_evaluated=True,
            legs=[
               ItineraryTransportationLeg(
                  from_station=AFRICA,
                  to_station=AMERICAS,
                  start_time=TIME_11_30_AM,
                  end_time=TIME_11_45_AM,
                  transportation=TransportationName.ZOOMOBILE,
                  added_as_attraction=False ),
               ItineraryTransportationLeg(
                  from_station=AMERICAS,
                  to_station=AFRICA,
                  start_time=TIME_11_45_AM,
                  end_time=TIME_12_00_PM,
                  transportation=TransportationName.ZOOMOBILE,
                  added_as_attraction=False ),
            ],
            route_marker_sequences=[ [ 'm-1', 'm-2' ], [ 'm-3' ] ] ),
      ] )
   save_provider_conn.commit()
   cur.close()

   transport = save_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, ROUTE, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ? AND ADDED_AS_ATTRACTION = 0;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchone()
   legs = save_provider_conn.execute(
      """   SELECT FROM_STATION, TO_STATION, START_TIME, END_TIME
            FROM ItineraryTransportationLeg
            ORDER BY START_TIME;
      """
   ).fetchall()
   markers = save_provider_conn.execute(
      """   SELECT SEQUENCE, MARKER_ORDER, MARKER_ID
            FROM ItineraryTransportationRouteMarker
            ORDER BY SEQUENCE, MARKER_ORDER;
      """
   ).fetchall()

   assert transport is not None
   assert dict( transport ) == {
      'START_TIME': TIME_11_30_AM,
      'END_TIME': TIME_12_00_PM,
      'ROUTE': 'summer',
      'BULK_TRANSIT_EVALUATED': 1,
   }
   assert [
      {
         'FROM_STATION': leg[ 'FROM_STATION' ],
         'TO_STATION': leg[ 'TO_STATION' ],
         'START_TIME': leg[ 'START_TIME' ],
         'END_TIME': leg[ 'END_TIME' ],
      }
      for leg in legs
   ] == [
      {
         'FROM_STATION': AFRICA,
         'TO_STATION': AMERICAS,
         'START_TIME': TIME_11_30_AM,
         'END_TIME': TIME_11_45_AM,
      },
      {
         'FROM_STATION': AMERICAS,
         'TO_STATION': AFRICA,
         'START_TIME': TIME_11_45_AM,
         'END_TIME': TIME_12_00_PM,
      },
   ]
   assert [
      {
         'SEQUENCE': marker[ 'SEQUENCE' ],
         'MARKER_ORDER': marker[ 'MARKER_ORDER' ],
         'MARKER_ID': marker[ 'MARKER_ID' ],
      }
      for marker in markers
   ] == [
      { 'SEQUENCE': Position.FIRST, 'MARKER_ORDER': Position.FIRST, 'MARKER_ID': 'm-1' },
      { 'SEQUENCE': Position.FIRST, 'MARKER_ORDER': Position.SECOND, 'MARKER_ID': 'm-2' },
      { 'SEQUENCE': Position.SECOND, 'MARKER_ORDER': Position.FIRST, 'MARKER_ID': 'm-3' },
   ]


def Test_SaveItineraryEvents_TestLunchEvent_ExpectPersistedRow(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_events(
      cur,
      [
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00,
            end_time=DateValues.add_minutes_to_time( TIME_12_00, 30 ) ),
      ] )
   save_provider_conn.commit()
   cur.close()

   row = save_provider_conn.execute(
      """   SELECT EVENT_TYPE, START_TIME, END_TIME
            FROM ItineraryEvent;
      """
   ).fetchone()

   assert row is not None
   assert dict( row ) == {
      'EVENT_TYPE': ItineraryEventType.LUNCH.value,
      'START_TIME': DateValues.normalize_itinerary_schedule_time( TIME_12_00 ),
      'END_TIME': DateValues.add_minutes_to_time( TIME_12_00, 30 ),
   }


def Test_SaveItineraryGuardiansTalks_TestEmptyList_ExpectNoRows(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_guardians_talks( cur, [] )
   save_provider_conn.commit()
   cur.close()

   count = save_provider_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryGuardiansTalk;'
   ).fetchone()

   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_SaveItineraryWildEncounters_TestEmptyList_ExpectNoRows(
      save_provider_conn: sqlite3.Connection ) -> None:
   cur = save_provider_conn.cursor()
   SaveItineraryProvider.save_itinerary_wild_encounters( cur, [] )
   save_provider_conn.commit()
   cur.close()

   count = save_provider_conn.execute(
      'SELECT COUNT(*) AS COUNT FROM ItineraryWildEncounter;'
   ).fetchone()

   assert count is not None
   assert count[ 'COUNT' ] == 0


def Test_SaveValidatedItinerary_TestOrchestration_ExpectSubSaversInvoked(
      save_provider_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[
         AnimalDiff(
            species=LION,
            exhibit=SAVANNA,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
      attractions=[
         AttractionDiff(
            name=CAROUSEL,
            old_likelihood=None,
            new_likelihood=3 ),
      ],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00_PM,
            end_time=DateValues.add_minutes_to_time( TIME_12_00_PM, 30 ) ),
      ],
      transportations=[
         TransportationDiff(
            name=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=True ),
      ],
   )

   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_date',
      lambda cur, visit_date, arrival_time, departure_time: calls.append( 'date' ) )
   monkeypatch.setattr(
      'api.itinerary.data_access.save_itinerary_provider.ItineraryExhibitProvider.save_itinerary_exhibits',
      lambda cur, exhibits: calls.append( f'exhibits:{ ",".join( exhibits ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_animals',
      lambda cur, animals: calls.append( f'animals:{ len( animals ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_attractions',
      lambda cur, attractions: calls.append( f'attractions:{ len( attractions ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_transportations',
      lambda cur, transportations: calls.append(
         f'transportations:{ len( transportations ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_guardians_talks',
      lambda cur, talks: calls.append( f'talks:{ len( talks ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_wild_encounters',
      lambda cur, encounters: calls.append( f'encounters:{ len( encounters ) }' ) )
   monkeypatch.setattr(
      SaveItineraryProvider,
      'save_itinerary_events',
      lambda cur, events: calls.append( f'events:{ len( events ) }' ) )

   result = SaveItineraryProvider.save_validated_itinerary(
      save_provider_conn,
      VISIT_DATE,
      validated,
      selected_exhibits=[ SAVANNA ] )

   assert result is True
   assert calls == [
      'date',
      f'exhibits:{ SAVANNA }',
      'animals:1',
      'attractions:1',
      'transportations:1',
      'talks:0',
      'encounters:0',
      'events:1',
   ]


def Test_SaveValidatedItinerary_TestEmptyPayload_ExpectDateAndCommit(
      save_provider_conn: sqlite3.Connection ) -> None:
   result = SaveItineraryProvider.save_validated_itinerary(
      save_provider_conn,
      VISIT_DATE,
      _empty_validated(),
      selected_exhibits=[ SAVANNA ] )

   date_row = save_provider_conn.execute(
      """   SELECT ITINERARY_DATE, ARRIVAL_TIME, DEPARTURE_TIME
            FROM ItineraryDate;
      """
   ).fetchone()
   exhibit_row = save_provider_conn.execute(
      'SELECT EXHIBIT FROM ItineraryExhibit;'
   ).fetchone()

   assert result is True
   assert date_row is not None
   assert dict( date_row ) == {
      'ITINERARY_DATE': str( VISIT_DATE ),
      'ARRIVAL_TIME': ARRIVAL_TIME,
      'DEPARTURE_TIME': DEPARTURE_TIME,
   }
   assert exhibit_row is not None
   assert exhibit_row[ 'EXHIBIT' ] == SAVANNA


def Test_SaveValidatedItinerary_TestMatchingRideLeg_ExpectTransportationAnimalCommitted(
      save_provider_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.domain.itinerary_transportation_animal_likelihood_resolver.'
      'AnimalCoordinator.get_animals_for_saved_itinerary',
      lambda **kwargs: [] )
   save_provider_conn.execute(
      """   INSERT INTO TransportationAnimal (
               TRANSPORTATION,
               FROM_STATION,
               TO_STATION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES (
               'Zoomobile',
               'Canadian Domain Zoomobile Station',
               'Africa Zoomobile Station',
               'Masai Giraffe',
               'Africa Savanna',
               'Outdoor'
            );
      """ )
   start_time = DateValues.display_time_string( time( 10, 20 ) )
   end_time = DateValues.display_time_string( time( 10, 30 ) )
   save_provider_conn.execute(
      """   INSERT INTO ItineraryTransportationLeg (
               TRANSPORTATION,
               ADDED_AS_ATTRACTION,
               FROM_STATION,
               TO_STATION,
               START_TIME,
               END_TIME
            )
            VALUES (
               'Zoomobile',
               0,
               'Canadian Domain Zoomobile Station',
               'Africa Zoomobile Station',
               ?,
               ?
            );
      """,
      ( start_time, end_time ) )
   save_provider_conn.commit()

   result = SaveItineraryProvider.save_validated_itinerary(
      save_provider_conn,
      VISIT_DATE,
      _empty_validated() )

   giraffe = save_provider_conn.execute(
      """   SELECT
               ADDED_BY_TRANSPORTATION,
               NEW_LIKELIHOOD,
               START_TIME,
               END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = 'Masai Giraffe'
              AND EXHIBIT = 'Africa Savanna'
              AND ENCLOSURE_NAME = 'Outdoor';
      """ ).fetchone()

   assert result is True
   assert giraffe is not None
   assert dict( giraffe ) == {
      'ADDED_BY_TRANSPORTATION': 1,
      'NEW_LIKELIHOOD': 0,
      'START_TIME': None,
      'END_TIME': None,
   }
