from __future__ import annotations

from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.search.viewing_spot_key_builder import ViewingSpotKeyBuilder
from api.guardians.data_access.guardians_talk_animal_record import GuardiansTalkAnimalRecord
from api.guardians.domain.guardians_talk_identity import GuardiansTalkIdentity
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.itinerary.routing.loop_schedule_pin import LoopSchedulePin
from api.itinerary.scheduling.bulk.guardians_talk_animal_coverer import GuardiansTalkAnimalCoverer
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.models.animal_diff import AnimalDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums import Position, ScheduleItemKind

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
TIME_11_05_AM = DateValues.display_time_string( time( 11, 5 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
TIME_3_00_PM = DateValues.display_time_string( time( 15, 0 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )
TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK

CARIBOU_TALK = 'Caribou'
CARIBOU_LINK = GuardiansTalkAnimalRecord(
   talk_name=CARIBOU_TALK,
   location=TUNDRA_TREK,
   species='Caribou',
   exhibit=TUNDRA_TREK,
)

CARIBOU_DIFF = AnimalDiff(
   species='Caribou',
   exhibit=TUNDRA_TREK,
   old_likelihood=100,
   new_likelihood=100,
   covered_by_talk=True,
   start_time=TIME_3_00_PM,
   end_time=TIME_3_30_PM,
)

DELETED_CARIBOU_TALK = GuardiansTalkDiff(
   name=CARIBOU_TALK,
   is_deleted=True,
   start_time=TIME_3_00_PM,
   end_time=TIME_3_30_PM,
   location=TUNDRA_TREK,
)

PENGUIN_TALK = TestPlaces.animals.AFRICAN_PENGUIN
LION_TALK = TestPlaces.animals.AFRICAN_LION
LION_TALK_START_TIME = DateValues.display_time_string( time( 11, 0 ) )
LION_TALK_END_TIME = DateValues.add_minutes_to_time( LION_TALK_START_TIME, 30 )
OTTER_TALK = 'North American River Otter'

PENGUIN_INDOOR_ROW = ItineraryAnimalRecord(
   species=PENGUIN_TALK,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.INDOOR,
   new_likelihood=100,
)

PENGUIN_OUTDOOR_ROW = ItineraryAnimalRecord(
   species=PENGUIN_TALK,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   new_likelihood=100,
)

LION_ROW = ItineraryAnimalRecord(
   species=LION_TALK,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=None,
   new_likelihood=100,
)

LION_LINK = GuardiansTalkAnimalRecord(
   talk_name=LION_TALK,
   location=AFRICA_SAVANNA,
   species=LION_TALK,
   exhibit=AFRICA_SAVANNA,
)

OTTER_OUTDOOR_ROW = ItineraryAnimalRecord(
   species=OTTER_TALK,
   exhibit=AMERICAS_PAVILION,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   new_likelihood=100,
)

OTTER_INDOOR_ROW = ItineraryAnimalRecord(
   species=OTTER_TALK,
   exhibit=AMERICAS_PAVILION,
   enclosure_name=TestPlaces.enclosures.INDOOR,
   new_likelihood=100,
)

COVERER_SCHEMA = """
CREATE TABLE GuardiansTalkAnimal (
   TALK_NAME        TEXT        NOT NULL,
   LOCATION         TEXT        NOT NULL,
   SPECIES          TEXT        NOT NULL,
   EXHIBIT          TEXT        NOT NULL,
   ENCLOSURE_NAME   TEXT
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
"""


def _talk_stop( *, name: str, enclosure_name: str | None = None ) -> ItineraryStop:
   return ItineraryStop(
      schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
      item_key=GuardiansTalkIdentity.item_key( name, enclosure_name ),
      walk_node_ids=( 'v-0001', ),
      is_fixed_time=True,
      start_time=LION_TALK_START_TIME,
      end_time=LION_TALK_END_TIME,
   )


def _penguin_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id='africa_savanna_canadian_domain',
      viewing_spot_index=1,
      stop=_talk_stop( name=PENGUIN_TALK, enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      start_seconds=DateValues.time_value_in_seconds( LION_TALK_START_TIME ),
      end_seconds=DateValues.time_value_in_seconds( LION_TALK_END_TIME ),
   )


def _lion_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id='africa_savanna_canadian_domain',
      viewing_spot_index=0,
      stop=_talk_stop( name=LION_TALK ),
      start_seconds=DateValues.time_value_in_seconds( LION_TALK_START_TIME ),
      end_seconds=DateValues.time_value_in_seconds( LION_TALK_END_TIME ),
   )


def _otter_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id='americas_pavilion',
      viewing_spot_index=11,
      stop=ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=GuardiansTalkIdentity.item_key( OTTER_TALK, TestPlaces.enclosures.INDOOR ),
         walk_node_ids=( 'v-0001', ),
         is_fixed_time=True,
         start_time=TIME_2_00_PM,
         end_time=TIME_2_30_PM,
      ),
      start_seconds=DateValues.time_value_in_seconds( TIME_2_00_PM ),
      end_seconds=DateValues.time_value_in_seconds( TIME_2_30_PM ),
   )


@pytest.fixture
def talk_coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


@pytest.fixture
def penguin_coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( COVERER_SCHEMA )
   conn.execute(
      """   INSERT INTO GuardiansTalkAnimal (
               TALK_NAME,
               LOCATION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      (
         PENGUIN_TALK,
         AFRICA_SAVANNA,
         PENGUIN_TALK,
         AFRICA_SAVANNA,
         TestPlaces.enclosures.OUTDOOR,
      ),
   )
   conn.executemany(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               COVERED_BY_TALK,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ?, 100, 0, NULL, NULL );
      """,
      [
         ( PENGUIN_TALK, AFRICA_SAVANNA, TestPlaces.enclosures.INDOOR ),
         ( PENGUIN_TALK, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ),
      ],
   )
   conn.commit()

   yield conn

   conn.close()


@pytest.fixture
def lion_coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( COVERER_SCHEMA )
   conn.execute(
      """   INSERT INTO GuardiansTalkAnimal (
               TALK_NAME,
               LOCATION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES ( ?, ?, ?, ?, NULL );
      """,
      (
         LION_TALK,
         AFRICA_SAVANNA,
         LION_TALK,
         AFRICA_SAVANNA,
      ),
   )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               COVERED_BY_TALK,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, NULL, 100, 0, NULL, NULL );
      """,
      ( LION_TALK, AFRICA_SAVANNA ),
   )
   conn.commit()

   yield conn

   conn.close()


@pytest.fixture
def otter_coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( COVERER_SCHEMA )
   conn.execute(
      """   INSERT INTO GuardiansTalkAnimal (
               TALK_NAME,
               LOCATION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      (
         OTTER_TALK,
         AMERICAS_PAVILION,
         OTTER_TALK,
         AMERICAS_PAVILION,
         TestPlaces.enclosures.INDOOR,
      ),
   )
   conn.executemany(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               COVERED_BY_TALK,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, ?, ?, 100, 0, NULL, NULL );
      """,
      [
         ( OTTER_TALK, AMERICAS_PAVILION, TestPlaces.enclosures.OUTDOOR ),
         ( OTTER_TALK, AMERICAS_PAVILION, TestPlaces.enclosures.INDOOR ),
      ],
   )
   conn.commit()

   yield conn

   conn.close()


def Test_UncoverForUnavailableTalks_TestDeletedCaribouTalkCoveredAnimal_ExpectThreeMinuteWindow(
      talk_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ CARIBOU_LINK ] if talk_name == CARIBOU_TALK else [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 3 * 60 )

   animals = [
      AnimalDiff(
         species=CARIBOU_DIFF.species,
         exhibit=CARIBOU_DIFF.exhibit,
         old_likelihood=CARIBOU_DIFF.old_likelihood,
         new_likelihood=CARIBOU_DIFF.new_likelihood,
         covered_by_talk=CARIBOU_DIFF.covered_by_talk,
         start_time=CARIBOU_DIFF.start_time,
         end_time=CARIBOU_DIFF.end_time,
      ),
   ]

   result = GuardiansTalkAnimalCoverer.uncover_for_unavailable_talks(
      talk_coverer_conn,
      animals,
      [ DELETED_CARIBOU_TALK ],
   )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time == TIME_3_00_PM
   assert result[ Position.FIRST ].end_time == DateValues.display_time_string( time( 15, 3 ) )


def Test_UncoverForUnavailableTalks_TestDeletedTalkWithoutEnclosureDuration_ExpectScheduleCleared(
      talk_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ CARIBOU_LINK ] if talk_name == CARIBOU_TALK else [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: None )

   animals = [
      AnimalDiff(
         species=CARIBOU_DIFF.species,
         exhibit=CARIBOU_DIFF.exhibit,
         old_likelihood=CARIBOU_DIFF.old_likelihood,
         new_likelihood=CARIBOU_DIFF.new_likelihood,
         covered_by_talk=CARIBOU_DIFF.covered_by_talk,
         start_time=CARIBOU_DIFF.start_time,
         end_time=CARIBOU_DIFF.end_time,
      ),
   ]

   result = GuardiansTalkAnimalCoverer.uncover_for_unavailable_talks(
      talk_coverer_conn,
      animals,
      [ DELETED_CARIBOU_TALK ],
   )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time is None
   assert result[ Position.FIRST ].end_time is None


def Test_KeysToCover_TestPenguinOutdoorLoopPin_ExpectOutdoorRowOnly(
      penguin_coverer_conn: sqlite3.Connection ) -> None:
   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      penguin_coverer_conn,
      [ _penguin_loop_pin() ],
      [ PENGUIN_INDOOR_ROW, PENGUIN_OUTDOOR_ROW ],
   )

   assert set( covered ) == {
      ViewingSpotKeyBuilder.from_values(
         PENGUIN_TALK,
         AFRICA_SAVANNA,
         TestPlaces.enclosures.OUTDOOR ),
   }


def Test_ApplyAndRestore_TestPenguinOutdoor_ExpectIndoorUntouched(
      penguin_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 5 * 60 )

   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      penguin_coverer_conn,
      [ _penguin_loop_pin() ],
      [ PENGUIN_INDOOR_ROW, PENGUIN_OUTDOOR_ROW ],
   )

   GuardiansTalkAnimalCoverer.apply( penguin_coverer_conn, covered )

   rows_by_enclosure = {
      row[ 'ENCLOSURE_NAME' ]: row
      for row in penguin_coverer_conn.execute(
         """   SELECT ENCLOSURE_NAME, COVERED_BY_TALK, START_TIME, END_TIME
               FROM ItineraryAnimal
               WHERE SPECIES = 'African Penguin';
         """,
      ).fetchall()
   }

   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'COVERED_BY_TALK' ] == 1
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'START_TIME' ] == LION_TALK_START_TIME
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'END_TIME' ] == LION_TALK_END_TIME
   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'COVERED_BY_TALK' ] == 0
   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'START_TIME' ] is None

   cur = penguin_coverer_conn.cursor()
   restored = GuardiansTalkAnimalCoverer.restore_after_removed(
      cur,
      penguin_coverer_conn,
      talk_name=PENGUIN_TALK,
      talk_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( LION_TALK_START_TIME ),
         end_seconds=DateValues.time_value_in_seconds( LION_TALK_END_TIME ),
      ),
      animal_rows=[
         ItineraryAnimalRecord(
            species=PENGUIN_TALK,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.INDOOR,
            covered_by_talk=False,
         ),
         ItineraryAnimalRecord(
            species=PENGUIN_TALK,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            covered_by_talk=True,
            start_time=LION_TALK_START_TIME,
            end_time=LION_TALK_END_TIME,
         ),
      ],
   )
   penguin_coverer_conn.commit()
   cur.close()

   assert len( restored.animals ) == 1
   assert restored.animals[ Position.FIRST ].enclosure_name == TestPlaces.enclosures.OUTDOOR
   assert restored.replacement_end_seconds == DateValues.time_value_in_seconds( TIME_11_05_AM )

   rows_by_enclosure = {
      row[ 'ENCLOSURE_NAME' ]: row
      for row in penguin_coverer_conn.execute(
         """   SELECT ENCLOSURE_NAME, COVERED_BY_TALK, START_TIME, END_TIME
               FROM ItineraryAnimal
               WHERE SPECIES = 'African Penguin';
         """,
      ).fetchall()
   }

   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'COVERED_BY_TALK' ] == 0
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'START_TIME' ] == LION_TALK_START_TIME
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'END_TIME' ] == TIME_11_05_AM
   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'COVERED_BY_TALK' ] == 0


def Test_KeysToCover_TestOtterIndoorLoopPin_ExpectIndoorRowOnly(
      otter_coverer_conn: sqlite3.Connection ) -> None:
   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      otter_coverer_conn,
      [ _otter_loop_pin() ],
      [ OTTER_OUTDOOR_ROW, OTTER_INDOOR_ROW ],
   )

   assert set( covered ) == {
      ViewingSpotKeyBuilder.from_values(
         OTTER_TALK,
         AMERICAS_PAVILION,
         TestPlaces.enclosures.INDOOR ),
   }


def Test_ApplyAndRestore_TestOtterIndoor_ExpectOutdoorUntouched(
      otter_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 5 * 60 )

   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      otter_coverer_conn,
      [ _otter_loop_pin() ],
      [ OTTER_OUTDOOR_ROW, OTTER_INDOOR_ROW ],
   )

   GuardiansTalkAnimalCoverer.apply( otter_coverer_conn, covered )

   rows_by_enclosure = {
      row[ 'ENCLOSURE_NAME' ]: row
      for row in otter_coverer_conn.execute(
         """   SELECT ENCLOSURE_NAME, COVERED_BY_TALK, START_TIME, END_TIME
               FROM ItineraryAnimal
               WHERE SPECIES = 'North American River Otter';
         """,
      ).fetchall()
   }

   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'COVERED_BY_TALK' ] == 1
   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'START_TIME' ] == TIME_2_00_PM
   assert rows_by_enclosure[ TestPlaces.enclosures.INDOOR ][ 'END_TIME' ] == TIME_2_30_PM
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'COVERED_BY_TALK' ] == 0
   assert rows_by_enclosure[ TestPlaces.enclosures.OUTDOOR ][ 'START_TIME' ] is None


def Test_KeysToCover_TestAfricanLionLoopPin_ExpectLionRowOnly(
      lion_coverer_conn: sqlite3.Connection ) -> None:
   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      lion_coverer_conn,
      [ _lion_loop_pin() ],
      [ LION_ROW ],
   )

   assert set( covered ) == {
      ViewingSpotKeyBuilder.from_values(
         LION_TALK,
         AFRICA_SAVANNA,
         None ),
   }


def Test_ApplyAndRestore_TestAfricanLion_ExpectEightMinuteWindow(
      lion_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk_start_time = LION_TALK_START_TIME
   talk_end_time = LION_TALK_END_TIME
   viewing_minutes = 8
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ LION_LINK ] if talk_name == LION_TALK else [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: viewing_minutes * 60 )

   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      lion_coverer_conn,
      [ _lion_loop_pin() ],
      [ LION_ROW ],
   )
   GuardiansTalkAnimalCoverer.apply( lion_coverer_conn, covered )

   row = lion_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = 'African Lion';
      """,
   ).fetchone()

   assert row is not None
   assert row[ 'COVERED_BY_TALK' ] == 1
   assert row[ 'START_TIME' ] == talk_start_time
   assert row[ 'END_TIME' ] == talk_end_time

   cur = lion_coverer_conn.cursor()
   restored = GuardiansTalkAnimalCoverer.restore_after_removed(
      cur,
      lion_coverer_conn,
      talk_name=LION_TALK,
      talk_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( talk_start_time ),
         end_seconds=DateValues.time_value_in_seconds( talk_end_time ),
      ),
      animal_rows=[
         ItineraryAnimalRecord(
            species=LION_TALK,
            exhibit=AFRICA_SAVANNA,
            covered_by_talk=True,
            start_time=talk_start_time,
            end_time=talk_end_time,
         ),
      ],
   )
   lion_coverer_conn.commit()
   cur.close()
   viewing_end_time = DateValues.add_minutes_to_time( talk_start_time, viewing_minutes )

   assert len( restored.animals ) == 1
   assert restored.replacement_end_seconds == DateValues.time_value_in_seconds(
      viewing_end_time )

   row = lion_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = 'African Lion';
      """,
   ).fetchone()

   assert row is not None
   assert row[ 'COVERED_BY_TALK' ] == 0
   assert row[ 'START_TIME' ] == talk_start_time
   assert row[ 'END_TIME' ] == viewing_end_time


def Test_KeysToCover_TestLinkWithoutMatchingAnimalRow_ExpectEmpty(
      lion_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ LION_LINK ] if talk_name == LION_TALK else [] )

   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      lion_coverer_conn,
      [ _lion_loop_pin() ],
      [ PENGUIN_OUTDOOR_ROW ],
   )

   assert covered == {}


def Test_Apply_TestEmptyCoveredDict_ExpectNoDatabaseChange(
      lion_coverer_conn: sqlite3.Connection ) -> None:
   GuardiansTalkAnimalCoverer.apply( lion_coverer_conn, {} )

   row = lion_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = 'African Lion';
      """,
   ).fetchone()

   assert row is not None
   assert row[ 'COVERED_BY_TALK' ] == 0
   assert row[ 'START_TIME' ] is None


def Test_RestoreAfterRemoved_TestMissingDuration_ExpectScheduleCleared(
      lion_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ LION_LINK ] if talk_name == LION_TALK else [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: None )
   covered = GuardiansTalkAnimalCoverer.keys_to_cover(
      lion_coverer_conn,
      [ _lion_loop_pin() ],
      [ LION_ROW ],
   )
   GuardiansTalkAnimalCoverer.apply( lion_coverer_conn, covered )

   cur = lion_coverer_conn.cursor()
   restored = GuardiansTalkAnimalCoverer.restore_after_removed(
      cur,
      lion_coverer_conn,
      talk_name=LION_TALK,
      talk_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( LION_TALK_START_TIME ),
         end_seconds=DateValues.time_value_in_seconds( LION_TALK_END_TIME ),
      ),
      animal_rows=[
         ItineraryAnimalRecord(
            species=LION_TALK,
            exhibit=AFRICA_SAVANNA,
            covered_by_talk=True,
            start_time=LION_TALK_START_TIME,
            end_time=LION_TALK_END_TIME,
         ),
      ],
   )
   lion_coverer_conn.commit()
   cur.close()

   assert restored.animals == []
   assert restored.replacement_end_seconds is None
   row = lion_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = 'African Lion';
      """,
   ).fetchone()

   assert row is not None
   assert row[ 'START_TIME' ] is None
   assert row[ 'END_TIME' ] is None


def Test_UncoverForUnavailableTalks_TestActiveTalk_ExpectNoChange(
      talk_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ CARIBOU_LINK ] )

   animals = [
      AnimalDiff(
         species='Caribou',
         exhibit=TUNDRA_TREK,
         old_likelihood=100,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=TIME_3_00_PM,
         end_time=TIME_3_30_PM,
      ),
   ]
   result = GuardiansTalkAnimalCoverer.uncover_for_unavailable_talks(
      talk_coverer_conn,
      animals,
      [
         GuardiansTalkDiff(
            name=CARIBOU_TALK,
            is_deleted=False,
            start_time=TIME_3_00_PM,
            end_time=TIME_3_30_PM,
            location=TUNDRA_TREK,
         ),
      ],
   )

   assert result[ Position.FIRST ].covered_by_talk is True
   assert result[ Position.FIRST ].start_time == TIME_3_00_PM


def Test_UncoverForUnavailableTalks_TestDeletedTalkInvalidTimes_ExpectNoChange(
      talk_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ CARIBOU_LINK ] )

   animals = [
      AnimalDiff(
         species='Caribou',
         exhibit=TUNDRA_TREK,
         old_likelihood=100,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=TIME_3_00_PM,
         end_time=TIME_3_30_PM,
      ),
   ]
   result = GuardiansTalkAnimalCoverer.uncover_for_unavailable_talks(
      talk_coverer_conn,
      animals,
      [
         GuardiansTalkDiff(
            name=CARIBOU_TALK,
            is_deleted=True,
            start_time=None,
            end_time=None,
            location=TUNDRA_TREK,
         ),
      ],
   )

   assert result[ Position.FIRST ].covered_by_talk is True


def Test_UncoverForUnavailableTalks_TestDeletedTalkUnlinkedAnimal_ExpectNoChange(
      talk_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ CARIBOU_LINK ] )

   animals = [
      AnimalDiff(
         species=LION_TALK,
         exhibit=AFRICA_SAVANNA,
         old_likelihood=100,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=LION_TALK_START_TIME,
         end_time=LION_TALK_END_TIME,
      ),
   ]
   result = GuardiansTalkAnimalCoverer.uncover_for_unavailable_talks(
      talk_coverer_conn,
      animals,
      [ DELETED_CARIBOU_TALK ],
   )

   assert result[ Position.FIRST ].covered_by_talk is True
   assert result[ Position.FIRST ].start_time == LION_TALK_START_TIME


def Test_RestoreAfterRemoved_TestUncoveredLinkedAnimal_ExpectSkipped(
      lion_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.guardians_talk_animal_coverer.GuardiansTalkAnimalProvider.fetch_animal_links',
      lambda conn, talk_name, **_kwargs: [ LION_LINK ] if talk_name == LION_TALK else [] )

   cur = lion_coverer_conn.cursor()
   restored = GuardiansTalkAnimalCoverer.restore_after_removed(
      cur,
      lion_coverer_conn,
      talk_name=LION_TALK,
      talk_block=TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( LION_TALK_START_TIME ),
         end_seconds=DateValues.time_value_in_seconds( LION_TALK_END_TIME ),
      ),
      animal_rows=[
         ItineraryAnimalRecord(
            species=LION_TALK,
            exhibit=AFRICA_SAVANNA,
            covered_by_talk=False,
         ),
      ],
   )
   cur.close()

   assert restored.animals == []
   assert restored.replacement_end_seconds is None
