from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.itinerary_provider import ItineraryProvider
from api.itinerary.data_access.itinerary_transportation_provider import ItineraryTransportationProvider
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.schedule_itinerary_item_provider import ScheduleItineraryItemProvider
from api.itinerary.data_access.schedule_itinerary_transportation_provider import ScheduleItineraryTransportationProvider
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.itinerary.scheduling.core.time_block_builder import TimeBlockBuilder
from api.itinerary.scheduling.unscheduling.guest_schedule_shift_applier import GuestScheduleShiftApplier
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryEventType, Position
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE
STATION_A = 'Station A'
STATION_B = 'Station B'
STATION_C = 'Station C'
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_15_AM = DateValues.display_time_string( time( 10, 15 ) )
TIME_10_17_AM = DateValues.display_time_string( time( 10, 17 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_10_32_AM = DateValues.display_time_string( time( 10, 32 ) )
TIME_10_45_AM = DateValues.display_time_string( time( 10, 45 ) )
TIME_10_47_AM = DateValues.display_time_string( time( 10, 47 ) )
TIME_10_52_AM = DateValues.display_time_string( time( 10, 52 ) )
TIME_11_08_AM = DateValues.display_time_string( time( 11, 8 ) )
TIME_11_15_AM = DateValues.display_time_string( time( 11, 15 ) )
TIME_11_38_AM = DateValues.display_time_string( time( 11, 38 ) )
TIME_11_45_AM = DateValues.display_time_string( time( 11, 45 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_12_38_PM = DateValues.display_time_string( time( 12, 38 ) )
TIME_12_40_PM = DateValues.display_time_string( time( 12, 40 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_08_PM = DateValues.display_time_string( time( 13, 8 ) )
TIME_1_10_PM = DateValues.display_time_string( time( 13, 10 ) )
TIME_1_15_PM = DateValues.display_time_string( time( 13, 15 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_20_PM = DateValues.display_time_string( time( 14, 20 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )
TIME_9_15_AM = DateValues.display_time_string( time( 9, 15 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
ZOOMOBILE_ATTRACTION_START = DateValues.display_time_string( time( 11, 0 ) )
ZOOMOBILE_ATTRACTION_END = DateValues.add_minutes_to_time( ZOOMOBILE_ATTRACTION_START, 30 )
ZOOMOBILE_TRANSIT_END = DateValues.display_time_string( time( 12, 0 ) )

class ShiftedTimes( NamedTuple ):
   start_time: str
   end_time: str


CHEETAH_KEY = ViewingSpotNameKey(
   species=TestPlaces.animals.CHEETAH,
   exhibit=AFRICA_SAVANNA,
)


ZOOMOBILE_TRANSIT_START = ZOOMOBILE_ATTRACTION_END
ZOOMOBILE_TRANSIT_ROUTE = 'zoomobile-route'
ZEBRA_TALK = TestPlaces.animals.GREVYS_ZEBRA
CAMEL_TALK = 'Bactrian Camel'
ZEBRA_TALK_KEY = GuardiansTalkScheduleItemKey(
   name=ZEBRA_TALK,
   start_time=DateValues.time_key_string( time( 12, 0 ) ) )

SHIFT_APPLIER_SCHEMA = """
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
   ENCLOSURE_NAME      TEXT
);

CREATE TABLE ItineraryAttraction (
   ATTRACTION           TEXT        NOT NULL PRIMARY KEY,
   OLD_LIKELIHOOD       INTEGER,
   NEW_LIKELIHOOD       INTEGER,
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

CREATE TABLE ItineraryEvent (
   EVENT_TYPE           TEXT        NOT NULL PRIMARY KEY,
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
"""


@pytest.fixture
def shift_applier_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( SHIFT_APPLIER_SCHEMA )

   yield conn

   conn.close()


def _insert_three_animal_schedule(
      conn: sqlite3.Connection,
      *,
      penguin_start: str,
      penguin_end: str ) -> SavedItinerary:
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
      ( AFRICAN_LION, AFRICA_SAVANNA, TIME_10_00_AM, TIME_10_15_AM ) )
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
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, TIME_10_17_AM, TIME_10_32_AM ) )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      ( AFRICAN_PENGUIN, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR, penguin_start, penguin_end ) )
   conn.commit()

   return SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_15_AM,
         ),
         ItineraryAnimalRecord(
            species=TestPlaces.animals.CHEETAH,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_17_AM,
            end_time=TIME_10_32_AM,
         ),
         ItineraryAnimalRecord(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            start_time=penguin_start,
            end_time=penguin_end,
         ),
      ],
   )


def _insert_zoomobile_transportation_schedule( conn: sqlite3.Connection ) -> SavedItinerary:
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


def _insert_adjacent_talk_unschedule_fixture(
      conn: sqlite3.Connection,
      *,
      include_camel_talk: bool ) -> SavedItinerary:
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      ( MASAI_GIRAFFE, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR, TIME_1_00_PM, TIME_1_10_PM ) )
   conn.execute(
      """   INSERT INTO ItineraryGuardiansTalk (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME,
               IS_DELETED
            )
            VALUES ( ?, '', NULL, ?, ?, 0 );
      """,
      ( ZEBRA_TALK, ZOOMOBILE_TRANSIT_END, TIME_12_30_PM ) )

   if include_camel_talk:
      conn.execute(
         """   INSERT INTO ItineraryGuardiansTalk (
                  TALK_NAME,
                  LOCATION,
                  ENCLOSURE_NAME,
                  START_TIME,
                  END_TIME,
                  IS_DELETED
               )
               VALUES ( ?, '', NULL, ?, ?, 0 );
         """,
         ( CAMEL_TALK, TIME_12_30_PM, TIME_1_00_PM ) )

   conn.commit()

   return SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 7, 1 ) ),
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=MASAI_GIRAFFE,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            start_time=TIME_1_00_PM,
            end_time=TIME_1_10_PM,
         ),
      ],
      guardians_talk_rows=[
         ItineraryGuardiansTalkRecord(
            talk_name=ZEBRA_TALK,
            start_time=ZOOMOBILE_TRANSIT_END,
            end_time=TIME_12_30_PM,
            is_deleted=False,
         ),
         *(
            [
               ItineraryGuardiansTalkRecord(
                  talk_name=CAMEL_TALK,
                  start_time=TIME_12_30_PM,
                  end_time=TIME_1_00_PM,
                  is_deleted=False,
               ),
            ]
            if include_camel_talk
            else []
         ),
      ],
   )


def Test_ShiftedScheduleTimes_TestNegativeShift_ExpectEarlierBlock() -> None:
   shifted = GuestScheduleShiftApplier.shifted_schedule_times( TIME_10_45_AM, ZOOMOBILE_ATTRACTION_START, -15 * 60 )

   assert shifted == ( TIME_10_30_AM, TIME_10_45_AM )


def Test_ShiftedScheduleTimes_TestInvalidShift_ExpectNone() -> None:
   result = GuestScheduleShiftApplier.shifted_schedule_times( TIME_10_00_AM, TIME_10_15_AM, -DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ) )

   assert result is None


def Test_ResolveUnscheduledItemTimeBlock_TestAnimal_ExpectAnimalBlock() -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=None,
      departure_time=None,
      animal_rows=(
         ItineraryAnimalRecord(
            species=MASAI_GIRAFFE,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_15_AM,
            end_time=TIME_10_30_AM,
         ),
      ),
      attraction_rows=(),
      guardians_talk_rows=(),
      wild_encounter_rows=(),
   )

   block = GuestScheduleShiftApplier.resolve_unscheduled_item_time_block(
      saved_itinerary,
      ViewingSpotNameKey(
         species=MASAI_GIRAFFE,
         exhibit=AFRICA_SAVANNA,
      ),
   )

   assert block == TimeBlock(
      start_seconds=DateValues.time_value_in_seconds( TIME_10_15_AM ),
      end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ),
   )


def Test_ResolveUnscheduledItemTimeBlock_TestAttraction_ExpectAttractionBlock() -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=None,
      departure_time=None,
      animal_rows=(),
      attraction_rows=(
         ItineraryAttractionRecord(
            attraction=CONSERVATION_CAROUSEL,
            old_likelihood=None,
            new_likelihood=None,
            start_time=TIME_1_00_PM,
            end_time=TIME_1_15_PM,
         ),
      ),
      guardians_talk_rows=(),
      wild_encounter_rows=(),
   )

   block = GuestScheduleShiftApplier.resolve_unscheduled_item_time_block(
      saved_itinerary,
      AttractionScheduleItemKey( name=CONSERVATION_CAROUSEL ),
   )

   assert block == TimeBlock(
      start_seconds=DateValues.time_value_in_seconds( TIME_1_00_PM ),
      end_seconds=DateValues.time_value_in_seconds( TIME_1_15_PM ),
   )


def Test_ResolveUnscheduledItemTimeBlock_TestEvent_ExpectEventBlock() -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=None,
      departure_time=None,
      animal_rows=(),
      attraction_rows=(),
      guardians_talk_rows=(),
      wild_encounter_rows=(),
      event_rows=(
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=ZOOMOBILE_TRANSIT_END,
            end_time=TIME_12_30_PM,
         ),
      ),
   )

   block = GuestScheduleShiftApplier.resolve_unscheduled_item_time_block(
      saved_itinerary,
      ItineraryEventType.LUNCH,
   )

   assert block == TimeBlock(
      start_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_TRANSIT_END ),
      end_seconds=DateValues.time_value_in_seconds( TIME_12_30_PM ),
   )


def Test_ApplyForUnschedule_TestMiddleAnimal_ExpectLaterItemsShiftedEarlier(
      shift_applier_conn: sqlite3.Connection ) -> None:
   saved_itinerary = _insert_three_animal_schedule(
      shift_applier_conn,
      penguin_start=TIME_10_47_AM,
      penguin_end=DateValues.display_time_string( time( 11, 2 ) ) )
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=saved_itinerary,
      schedule_item_key=CHEETAH_KEY )
   shift_applier_conn.commit()
   cur.close()

   penguin = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( AFRICAN_PENGUIN, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ),
   ).fetchone()

   assert penguin is not None
   assert penguin[ 'START_TIME' ] == TIME_10_32_AM
   assert penguin[ 'END_TIME' ] == TIME_10_47_AM


def Test_ApplyForUnschedule_TestMiddleAnimalWithDeliberateGap_ExpectGapPreserved(
      shift_applier_conn: sqlite3.Connection ) -> None:
   saved_itinerary = _insert_three_animal_schedule(
      shift_applier_conn,
      penguin_start=TIME_10_52_AM,
      penguin_end=DateValues.display_time_string( time( 11, 7 ) ) )
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=saved_itinerary,
      schedule_item_key=CHEETAH_KEY )
   shift_applier_conn.commit()
   cur.close()

   penguin = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( AFRICAN_PENGUIN, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ),
   ).fetchone()

   assert penguin is not None
   assert penguin[ 'START_TIME' ] == DateValues.display_time_string( time( 10, 37 ) )
   assert penguin[ 'END_TIME' ] == TIME_10_52_AM


def Test_ApplyForUnschedule_TestAttractionZoomobile_ExpectTransitLegsShiftedEarlier(
      shift_applier_conn: sqlite3.Connection ) -> None:
   saved_itinerary = _insert_zoomobile_transportation_schedule( shift_applier_conn )
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=saved_itinerary,
      schedule_item_key=AttractionScheduleItemKey( name=TransportationName.ZOOMOBILE ) )
   shift_applier_conn.commit()
   cur.close()

   transit_row = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 0;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchone()
   legs = shift_applier_conn.execute(
      """   SELECT FROM_STATION, TO_STATION, START_TIME, END_TIME
            FROM ItineraryTransportationLeg
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 0
            ORDER BY START_TIME;
      """,
      ( TransportationName.ZOOMOBILE, ),
   ).fetchall()

   assert transit_row is not None
   assert transit_row[ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_START
   assert transit_row[ 'END_TIME' ] == ZOOMOBILE_ATTRACTION_END
   assert transit_row[ 'BULK_TRANSIT_EVALUATED' ] == 1
   assert len( legs ) == 2
   assert legs[ Position.FIRST ][ 'FROM_STATION' ] == STATION_A
   assert legs[ Position.FIRST ][ 'TO_STATION' ] == STATION_B
   assert legs[ Position.FIRST ][ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_START
   assert legs[ Position.FIRST ][ 'END_TIME' ] == TIME_11_15_AM
   assert legs[ Position.SECOND ][ 'FROM_STATION' ] == STATION_B
   assert legs[ Position.SECOND ][ 'TO_STATION' ] == STATION_C
   assert legs[ Position.SECOND ][ 'START_TIME' ] == TIME_11_15_AM
   assert legs[ Position.SECOND ][ 'END_TIME' ] == ZOOMOBILE_ATTRACTION_END


def Test_ShiftItemsAfterUnschedule_TestWovenTalkRemoved_ExpectLaterAnimalShiftedEarlier(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( AFRICAN_LION, AFRICA_SAVANNA, ZOOMOBILE_ATTRACTION_START, TIME_11_08_AM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, ZOOMOBILE_ATTRACTION_END, TIME_11_38_AM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ),
      shift_seconds=-22 * 60,
      freed_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ),
         end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ),
      ) )
   shift_applier_conn.commit()
   cur.close()

   cheetah = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
   ).fetchone()

   assert cheetah is not None
   assert cheetah[ 'START_TIME' ] == TIME_11_08_AM
   assert cheetah[ 'END_TIME' ] == DateValues.display_time_string( time( 11, 16 ) )


def Test_ApplyForUnschedule_TestZebraRemovedWithAdjacentCamel_ExpectGiraffeUnshifted(
      shift_applier_conn: sqlite3.Connection ) -> None:
   saved_itinerary = _insert_adjacent_talk_unschedule_fixture(
      shift_applier_conn,
      include_camel_talk=True )
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=saved_itinerary,
      schedule_item_key=ZEBRA_TALK_KEY )
   shift_applier_conn.commit()
   cur.close()

   giraffe = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( MASAI_GIRAFFE, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ),
   ).fetchone()

   assert giraffe is not None
   assert giraffe[ 'START_TIME' ] == TIME_1_00_PM
   assert giraffe[ 'END_TIME' ] == TIME_1_10_PM


def Test_ApplyForUnschedule_TestZebraRemovedWithoutReplacement_ExpectGiraffeShiftedEarlier(
      shift_applier_conn: sqlite3.Connection ) -> None:
   saved_itinerary = _insert_adjacent_talk_unschedule_fixture(
      shift_applier_conn,
      include_camel_talk=False )
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=saved_itinerary,
      schedule_item_key=ZEBRA_TALK_KEY )
   shift_applier_conn.commit()
   cur.close()

   giraffe = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?
              AND ENCLOSURE_NAME = ?;
      """,
      ( MASAI_GIRAFFE, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ),
   ).fetchone()

   assert giraffe is not None
   assert giraffe[ 'START_TIME' ] == TIME_12_30_PM
   assert giraffe[ 'END_TIME' ] == TIME_12_40_PM


def Test_ResolveUnscheduledItemTimeBlock_TestUnknownKey_ExpectNone() -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=None,
      departure_time=None,
      animal_rows=(),
      attraction_rows=(),
      guardians_talk_rows=(),
      wild_encounter_rows=(),
   )

   result = GuestScheduleShiftApplier.resolve_unscheduled_item_time_block(
      saved_itinerary,
      ViewingSpotNameKey(
         species='Missing Animal',
         exhibit=AFRICA_SAVANNA,
      ),
   )

   assert result is None


def Test_ApplyForUnschedule_TestUnknownKey_ExpectNoop(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( AFRICAN_LION, AFRICA_SAVANNA, ZOOMOBILE_ATTRACTION_START, TIME_11_08_AM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.apply_for_unschedule(
      shift_applier_conn,
      cur,
      saved_itinerary=SavedItinerary(
         date_value=DATE_2026_06_15,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
         animal_rows=(),
      ),
      schedule_item_key=CHEETAH_KEY )
   shift_applier_conn.commit()
   cur.close()

   lion = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( AFRICAN_LION, AFRICA_SAVANNA ),
   ).fetchone()

   assert lion is not None
   assert lion[ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_START
   assert lion[ 'END_TIME' ] == TIME_11_08_AM


def Test_ShiftItemsAfterUnschedule_TestZeroShiftSeconds_ExpectNoop(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, ZOOMOBILE_ATTRACTION_END, TIME_11_38_AM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ),
      shift_seconds=0 )
   shift_applier_conn.commit()
   cur.close()

   cheetah = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
   ).fetchone()

   assert cheetah is not None
   assert cheetah[ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_END
   assert cheetah[ 'END_TIME' ] == TIME_11_38_AM


def Test_ShiftItemsAfterUnschedule_TestOverlapWithTalk_ExpectNoShift(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, TIME_12_30_PM, TIME_12_38_PM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryGuardiansTalk (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME,
               IS_DELETED
            )
            VALUES ( ?, '', NULL, ?, ?, 0 );
      """,
      ( CAMEL_TALK, ZOOMOBILE_TRANSIT_END, TIME_12_30_PM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( TIME_12_30_PM ),
      shift_seconds=-20 * 60,
      freed_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_TRANSIT_END ),
         end_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 12, 20 ) ) ),
      ) )
   shift_applier_conn.commit()
   cur.close()

   cheetah = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
   ).fetchone()

   assert cheetah is not None
   assert cheetah[ 'START_TIME' ] == TIME_12_30_PM
   assert cheetah[ 'END_TIME' ] == TIME_12_38_PM


def Test_ShiftItemsAfterUnschedule_TestLaterAttraction_ExpectShiftedEarlier(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAttraction (
               ATTRACTION,
               OLD_LIKELIHOOD,
               NEW_LIKELIHOOD,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, NULL, 3, ?, ? );
      """,
      ( CONSERVATION_CAROUSEL, ZOOMOBILE_ATTRACTION_END, TIME_11_45_AM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ),
      shift_seconds=-15 * 60 )
   shift_applier_conn.commit()
   cur.close()

   attraction = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAttraction
            WHERE ATTRACTION = ?;
      """,
      ( CONSERVATION_CAROUSEL, ),
   ).fetchone()

   assert attraction is not None
   assert attraction[ 'START_TIME' ] == TIME_11_15_AM
   assert attraction[ 'END_TIME' ] == ZOOMOBILE_ATTRACTION_END


def Test_ShiftItemsAfterUnschedule_TestLunchShiftedArrivalDepartureUntouched_ExpectShiftedSchedule(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryEvent (
               EVENT_TYPE,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ItineraryEventType.ARRIVAL.value, TIME_9_30_AM, TIME_9_30_AM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryEvent (
               EVENT_TYPE,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ItineraryEventType.LUNCH.value, TIME_12_30_PM, TIME_1_00_PM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryEvent (
               EVENT_TYPE,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ItineraryEventType.DEPARTURE.value, TIME_5_00_PM, TIME_5_00_PM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( TIME_12_30_PM ),
      shift_seconds=-20 * 60 )
   shift_applier_conn.commit()
   cur.close()

   events = {
      row[ 'EVENT_TYPE' ]: ( row[ 'START_TIME' ], row[ 'END_TIME' ] )
      for row in shift_applier_conn.execute(
         """   SELECT EVENT_TYPE, START_TIME, END_TIME
               FROM ItineraryEvent;
         """
      ).fetchall()
   }

   assert events[ ItineraryEventType.ARRIVAL.value ] == ( TIME_9_30_AM, TIME_9_30_AM )
   assert events[ ItineraryEventType.LUNCH.value ] == ( DateValues.display_time_string( time( 12, 10 ) ), TIME_12_40_PM )
   assert events[ ItineraryEventType.DEPARTURE.value ] == ( TIME_5_00_PM, TIME_5_00_PM )


def Test_ShiftItemsAfterUnschedule_TestWildEncounterOccupied_ExpectNoShift(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, TIME_1_00_PM, TIME_1_08_PM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryWildEncounter (
               WILD_ENCOUNTER,
               START_TIME,
               END_TIME,
               IS_DELETED
            )
            VALUES ( ?, ?, ?, 0 );
      """,
      ( TestPlaces.exhibits.AFRICAN_RAINFOREST, TIME_12_30_PM, TIME_1_00_PM ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( TIME_1_00_PM ),
      shift_seconds=-20 * 60,
      freed_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( TIME_12_40_PM ),
         end_seconds=DateValues.time_value_in_seconds( TIME_1_00_PM ),
      ) )
   shift_applier_conn.commit()
   cur.close()

   cheetah = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
   ).fetchone()

   assert cheetah is not None
   assert cheetah[ 'START_TIME' ] == TIME_1_00_PM
   assert cheetah[ 'END_TIME' ] == TIME_1_08_PM


def Test_ShiftItemsAfterUnschedule_TestCoveredByTalk_ExpectNotShifted(
      shift_applier_conn: sqlite3.Connection ) -> None:
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               COVERED_BY_TALK,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, 1, ?, ? );
      """,
      ( AFRICAN_LION, AFRICA_SAVANNA, ZOOMOBILE_ATTRACTION_END, TIME_11_38_AM ) )
   shift_applier_conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               COVERED_BY_TALK,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, 0, ?, ? );
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, DateValues.display_time_string( time( 11, 40 ) ), DateValues.display_time_string( time( 11, 48 ) ) ) )
   shift_applier_conn.commit()
   cur = shift_applier_conn.cursor()

   GuestScheduleShiftApplier.shift_items_after_unschedule(
      shift_applier_conn,
      cur,
      anchor_end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ),
      shift_seconds=-10 * 60 )
   shift_applier_conn.commit()
   cur.close()

   lion = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( AFRICAN_LION, AFRICA_SAVANNA ),
   ).fetchone()
   cheetah = shift_applier_conn.execute(
      """   SELECT START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ? AND EXHIBIT = ?;
      """,
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
   ).fetchone()

   assert lion is not None
   assert lion[ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_END
   assert lion[ 'END_TIME' ] == TIME_11_38_AM
   assert cheetah is not None
   assert cheetah[ 'START_TIME' ] == ZOOMOBILE_ATTRACTION_END
   assert cheetah[ 'END_TIME' ] == TIME_11_38_AM


def Test_ShiftedScheduleTimes_TestInvalidSourceTimes_ExpectNone() -> None:
   result = GuestScheduleShiftApplier.shifted_schedule_times( None, None, -60 )

   assert result is None


def Test_CollectFixedActivityBlocks_TestDeletedRows_ExpectSkipped(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_guardians_talk_rows',
      lambda conn: [
         ItineraryGuardiansTalkRecord(
            talk_name='Deleted Talk',
            start_time=TIME_10_00_AM,
            end_time=TIME_10_30_AM,
            is_deleted=True ),
         ItineraryGuardiansTalkRecord(
            talk_name='Live Talk',
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END,
            is_deleted=False ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_wild_encounter_rows',
      lambda conn: [
         ItineraryWildEncounterRecord(
            wild_encounter='Deleted Encounter',
            start_time=TIME_1_00_PM,
            end_time=DateValues.display_time_string( time( 13, 20 ) ),
            is_deleted=True ),
         ItineraryWildEncounterRecord(
            wild_encounter='Live Encounter',
            start_time=TIME_2_00_PM,
            end_time=TIME_2_20_PM,
            is_deleted=False ),
      ] )

   blocks = GuestScheduleShiftApplier._collect_fixed_activity_blocks(
      object(),
      freed_block=None )

   assert blocks == [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ), end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_END ) ),
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_2_00_PM ), end_seconds=DateValues.time_value_in_seconds( TIME_2_20_PM ) ),
   ]


def Test_ShiftedBlockOverlapsOccupied_TestInvalidShift_ExpectTrue() -> None:
   result = GuestScheduleShiftApplier._shifted_block_overlaps_occupied(
      TIME_10_00_AM,
      TIME_10_15_AM,
      -DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ),
      [] )

   assert result


def Test_GuestShiftWouldOverlapFixedActivity_TestAttractionOverlap_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [
         ItineraryAttractionRecord(
            attraction=CONSERVATION_CAROUSEL,
            old_likelihood=None,
            new_likelihood=100,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=TIME_11_15_AM ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_event_rows',
      lambda conn: [] )

   occupied = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_45_AM ), end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ) ),
   ]

   result = GuestScheduleShiftApplier._guest_shift_would_overlap_fixed_activity(
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60,
      occupied_blocks=occupied )

   assert result


def Test_GuestShiftWouldOverlapFixedActivity_TestTransportationOverlap_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_event_rows',
      lambda conn: [] )

   occupied = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_45_AM ), end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ) ),
   ]

   result = GuestScheduleShiftApplier._guest_shift_would_overlap_fixed_activity(
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60,
      occupied_blocks=occupied )

   assert result


def Test_GuestShiftWouldOverlapFixedActivity_TestEventOverlap_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_event_rows',
      lambda conn: [
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END ),
      ] )

   occupied = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_45_AM ), end_seconds=DateValues.time_value_in_seconds( ZOOMOBILE_ATTRACTION_START ) ),
   ]

   result = GuestScheduleShiftApplier._guest_shift_would_overlap_fixed_activity(
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60,
      occupied_blocks=occupied )

   assert result


def Test_ShiftGuestScheduledAnimalRows_TestInvalidShiftTimes_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=TIME_11_08_AM ),
      ] )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'shifted_schedule_times',
      lambda start_time, end_time, delta_seconds: None )
   monkeypatch.setattr(
      ScheduleItineraryItemProvider,
      'update_itinerary_animal_schedule',
      lambda *args, **kwargs: update_calls.append( 'updated' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_animal_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftGuestScheduledAttractionRows_TestBeforeAnchor_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [
         ItineraryAttractionRecord(
            attraction=CONSERVATION_CAROUSEL,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_15_AM ),
         ItineraryAttractionRecord(
            attraction=TestPlaces.exhibits.KIDS_ZOO,
            old_likelihood=None,
            new_likelihood=100,
            start_time=None,
            end_time=None ),
      ] )
   monkeypatch.setattr(
      ScheduleItineraryItemProvider,
      'update_itinerary_attraction_schedule',
      lambda *args, **kwargs: update_calls.append( 'updated' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_attraction_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftGuestScheduledTransportationRows_TestNoRouteOrBadLeg_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []
   call_count = { 'n': 0 }

   def _shifted(
         start_time: str | None,
         end_time: str | None,
         delta_seconds: int,
      ) -> ShiftedTimes | None:
      call_count[ 'n' ] += 1

      if call_count[ 'n' ] == 1:
         return ShiftedTimes( TIME_11_45_AM, DateValues.display_time_string( time( 12, 15 ) ) )

      return None

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END,
            route=None ),
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=True,
            start_time=ZOOMOBILE_TRANSIT_END,
            end_time=TIME_12_30_PM,
            route='summer',
            legs=[
               ItineraryTransportationLeg(
                  from_station='A',
                  to_station='B',
                  start_time=ZOOMOBILE_TRANSIT_END,
                  end_time=TIME_12_30_PM,
                  transportation=TestPlaces.transportation.ZOOMMOBILE,
                  added_as_attraction=True ),
            ] ),
      ] )
   monkeypatch.setattr( GuestScheduleShiftApplier, 'shifted_schedule_times', _shifted )
   monkeypatch.setattr(
      ItineraryTransportationProvider,
      'delete_itinerary_transportation_legs',
      lambda *args, **kwargs: update_calls.append( 'delete' ) )
   monkeypatch.setattr(
      ItineraryTransportationProvider,
      'insert_itinerary_transportation_legs',
      lambda *args, **kwargs: update_calls.append( 'insert' ) )
   monkeypatch.setattr(
      ScheduleItineraryTransportationProvider,
      'update_itinerary_transportation_schedule',
      lambda *args, **kwargs: update_calls.append( 'update' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_transportation_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftGuestScheduledEventRows_TestInvalidShift_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_event_rows',
      lambda conn: [
         ItineraryEventRecord(
            event_type=ItineraryEventType.ARRIVAL,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_15_AM ),
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END ),
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=None,
            end_time=None ),
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_30_AM ),
      ] )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'shifted_schedule_times',
      lambda start_time, end_time, delta_seconds: None )
   monkeypatch.setattr(
      ScheduleItineraryItemProvider,
      'update_itinerary_event_schedule',
      lambda *args, **kwargs: update_calls.append( 'updated' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_event_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftedBlockOverlapsOccupied_TestUnparseableShiftedTimes_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'shifted_schedule_times',
      lambda start_time, end_time, delta_seconds: ( 'bad', 'bad' ) )
   monkeypatch.setattr(
      TimeBlockBuilder,
      'from_schedule_times',
      lambda start_time, end_time: None )

   result = GuestScheduleShiftApplier._shifted_block_overlaps_occupied(
      ZOOMOBILE_ATTRACTION_START,
      ZOOMOBILE_ATTRACTION_END,
      -15 * 60,
      [] )

   assert result is True


def Test_GuestShiftWouldOverlapFixedActivity_TestUnscheduledAndBeforeAnchor_ExpectFalse(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [
         ItineraryAnimalRecord(
            species=TestPlaces.animals.CHEETAH,
            exhibit=AFRICA_SAVANNA,
            start_time=None,
            end_time=None ),
         ItineraryAnimalRecord(
            species='Lion',
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_30_AM ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [
         ItineraryAttractionRecord(
            attraction='Splash',
            old_likelihood=None,
            new_likelihood=1,
            start_time=None,
            end_time=None ),
         ItineraryAttractionRecord(
            attraction='Carousel',
            old_likelihood=None,
            new_likelihood=1,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_30_AM ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=1,
            added_as_attraction=True,
            start_time=None,
            end_time=None ),
      ] )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_event_rows',
      lambda conn: [
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=None,
            end_time=None ),
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_9_00_AM,
            end_time=TIME_9_30_AM ),
      ] )

   result = GuestScheduleShiftApplier._guest_shift_would_overlap_fixed_activity(
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60,
      occupied_blocks=[] )

   assert result is False


def Test_ShiftGuestScheduledAttractionRows_TestInvalidShiftTimes_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_attraction_rows',
      lambda conn: [
         ItineraryAttractionRecord(
            attraction='Splash',
            old_likelihood=None,
            new_likelihood=1,
            start_time=ZOOMOBILE_ATTRACTION_START,
            end_time=ZOOMOBILE_ATTRACTION_END ),
      ] )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'shifted_schedule_times',
      lambda start_time, end_time, delta_seconds: None )
   monkeypatch.setattr(
      ScheduleItineraryItemProvider,
      'update_itinerary_attraction_schedule',
      lambda *args, **kwargs: update_calls.append( 'updated' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_attraction_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftGuestScheduledAnimalRows_TestUnscheduled_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_animal_rows',
      lambda conn: [
         ItineraryAnimalRecord(
            species=TestPlaces.animals.CHEETAH,
            exhibit=AFRICA_SAVANNA,
            start_time=None,
            end_time=None ),
      ] )
   monkeypatch.setattr(
      ScheduleItineraryItemProvider,
      'update_itinerary_animal_schedule',
      lambda *args, **kwargs: update_calls.append( 'updated' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_animal_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []


def Test_ShiftGuestScheduledTransportationRows_TestUnscheduled_ExpectSkip(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   update_calls: list[ str ] = []

   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_itinerary_transportation_rows',
      lambda conn: [
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=1,
            added_as_attraction=True,
            start_time=None,
            end_time=None,
            route='summer' ),
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=1,
            added_as_attraction=True,
            start_time=ZOOMOBILE_TRANSIT_END,
            end_time=TIME_12_30_PM,
            route='summer',
            legs=[] ),
      ] )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'shifted_schedule_times',
      lambda start_time, end_time, delta_seconds: None )
   monkeypatch.setattr(
      ScheduleItineraryTransportationProvider,
      'update_itinerary_transportation_schedule',
      lambda *args, **kwargs: update_calls.append( 'update' ) )

   GuestScheduleShiftApplier._shift_guest_scheduled_transportation_rows(
      object(),
      object(),
      anchor_end_time=TIME_10_30_AM,
      delta_seconds=-15 * 60 )

   assert update_calls == []
