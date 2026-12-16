from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.attractions.data_access.attraction_animal_record import AttractionAnimalRecord
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.scheduling.bulk.attraction_animal_coverer import AttractionAnimalCoverer
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.models.animal_diff import AnimalDiff
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

AMUR_TIGER = TestPlaces.animals.AMUR_TIGER
AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_08_PM = DateValues.display_time_string( time( 12, 8 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )
WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO




KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU

COVERER_SCHEMA = """
CREATE TABLE AttractionAnimal (
   ATTRACTION       TEXT        NOT NULL,
   SPECIES          TEXT        NOT NULL,
   EXHIBIT          TEXT        NOT NULL,
   ENCLOSURE_NAME   TEXT,
   PRIMARY KEY ( ATTRACTION, SPECIES, EXHIBIT )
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

CREATE TABLE ItineraryAttraction (
   ATTRACTION           TEXT        NOT NULL PRIMARY KEY,
   OLD_LIKELIHOOD       INTEGER,
   NEW_LIKELIHOOD       INTEGER,
   START_TIME           TEXT,
   END_TIME             TEXT
);
"""

KANGAROO_ROW = ItineraryAnimalRecord(
   species=WESTERN_GREY_KANGAROO,
   exhibit=AUSTRALASIA_OUTDOOR,
   covered_by_talk=True,
   start_time=TIME_11_00_AM,
   end_time=TIME_11_30_AM,
)

TIGER_ROW = ItineraryAnimalRecord(
   species=AMUR_TIGER,
   exhibit=EURASIA_WILDS,
   start_time=TIME_12_00_PM,
   end_time=TIME_12_08_PM,
)

UNCOVERED_KANGAROO_ROW = ItineraryAnimalRecord(
   species=WESTERN_GREY_KANGAROO,
   exhibit=AUSTRALASIA_OUTDOOR,
   new_likelihood=100,
)


@pytest.fixture
def coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( COVERER_SCHEMA )
   conn.execute(
      """   INSERT INTO AttractionAnimal (
               ATTRACTION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES ( ?, ?, ?, NULL );
      """,
      (
         KANGAROO_WALK_THRU,
         WESTERN_GREY_KANGAROO,
         AUSTRALASIA_OUTDOOR,
      ) )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               START_TIME,
               END_TIME,
               COVERED_BY_TALK
            )
            VALUES ( ?, ?, NULL, ?, ?, 1 );
      """,
      (
         WESTERN_GREY_KANGAROO,
         AUSTRALASIA_OUTDOOR,
         TIME_11_00_AM,
         TIME_11_30_AM,
      ) )
   conn.commit()

   yield conn

   conn.close()


@pytest.fixture
def apply_coverer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( COVERER_SCHEMA )
   conn.execute(
      """   INSERT INTO AttractionAnimal (
               ATTRACTION,
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME
            )
            VALUES ( ?, ?, ?, NULL );
      """,
      (
         KANGAROO_WALK_THRU,
         WESTERN_GREY_KANGAROO,
         AUSTRALASIA_OUTDOOR,
      ) )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               COVERED_BY_TALK
            )
            VALUES ( ?, ?, NULL, 100, 0 );
      """,
      (
         WESTERN_GREY_KANGAROO,
         AUSTRALASIA_OUTDOOR,
      ) )
   conn.execute(
      """   INSERT INTO ItineraryAnimal (
               SPECIES,
               EXHIBIT,
               ENCLOSURE_NAME,
               NEW_LIKELIHOOD,
               START_TIME,
               END_TIME,
               COVERED_BY_TALK
            )
            VALUES ( ?, ?, NULL, 100, ?, ?, 0 );
      """,
      (
         AMUR_TIGER,
         EURASIA_WILDS,
         TIME_12_00_PM,
         TIME_12_08_PM,
      ) )
   conn.execute(
      """   INSERT INTO ItineraryAttraction (
               ATTRACTION,
               NEW_LIKELIHOOD,
               START_TIME,
               END_TIME
            )
            VALUES ( ?, 100, ?, ? );
      """,
      (
         KANGAROO_WALK_THRU,
         TIME_11_00_AM,
         TIME_11_30_AM,
      ) )
   conn.commit()

   yield conn

   conn.close()


def Test_KeysToCover_TestWalkThruAnimal_ExpectLinkedKangaroo(
      coverer_conn: sqlite3.Connection ) -> None:
   covered = AttractionAnimalCoverer.keys_to_cover(
      coverer_conn,
      [ KANGAROO_WALK_THRU ],
      [ KANGAROO_ROW, TIGER_ROW ] )

   assert len( covered ) == 1
   animal_row, attraction_name = next( iter( covered.values() ) )

   assert attraction_name == KANGAROO_WALK_THRU
   assert animal_row.species == WESTERN_GREY_KANGAROO


def Test_RestoreAfterRemoved_TestCoveredKangaroo_ExpectDefaultDurationSchedule(
      coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 5 * 60 )

   cur = coverer_conn.cursor()
   restored = AttractionAnimalCoverer.restore_after_removed(
      cur,
      coverer_conn,
      attraction_name=KANGAROO_WALK_THRU,
      attraction_block=TimeBlock(
         start_seconds=11 * 3600,
         end_seconds=11 * 3600 + 30 * 60 ),
      animal_rows=[ KANGAROO_ROW, TIGER_ROW ] )
   coverer_conn.commit()
   cur.close()

   row = coverer_conn.execute(
      """   SELECT START_TIME, END_TIME, COVERED_BY_TALK
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ),
   ).fetchone()

   assert restored.replacement_end_seconds == 11 * 3600 + 5 * 60
   assert row is not None
   assert row[ 'START_TIME' ] == TIME_11_00_AM
   assert row[ 'END_TIME' ] == DateValues.display_time_string( time( 11, 5 ) )
   assert row[ 'COVERED_BY_TALK' ] == 0


def Test_Apply_TestScheduledWalkThru_ExpectKangarooCoveredWithAttractionTimes(
      apply_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_20,
         arrival_time=TIME_9_00_AM,
         departure_time=TIME_5_00_PM,
         attraction_rows=[
            ItineraryAttractionRecord(
               attraction=KANGAROO_WALK_THRU,
               old_likelihood=None,
               new_likelihood=100,
               start_time=TIME_11_00_AM,
               end_time=TIME_11_30_AM,
            ),
         ],
      ) )

   covered = AttractionAnimalCoverer.keys_to_cover(
      apply_coverer_conn,
      [ KANGAROO_WALK_THRU ],
      [ UNCOVERED_KANGAROO_ROW, TIGER_ROW ],
   )

   AttractionAnimalCoverer.apply( apply_coverer_conn, covered )

   kangaroo = apply_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ),
   ).fetchone()
   tiger = apply_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME, END_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( AMUR_TIGER, EURASIA_WILDS ),
   ).fetchone()

   assert kangaroo is not None
   assert kangaroo[ 'COVERED_BY_TALK' ] == 1
   assert kangaroo[ 'START_TIME' ] == TIME_11_00_AM
   assert kangaroo[ 'END_TIME' ] == TIME_11_30_AM
   assert tiger is not None
   assert tiger[ 'COVERED_BY_TALK' ] == 0
   assert tiger[ 'START_TIME' ] == TIME_12_00_PM


def Test_Apply_TestEmptyCoveredMap_ExpectNoop(
      apply_coverer_conn: sqlite3.Connection ) -> None:
   AttractionAnimalCoverer.apply( apply_coverer_conn, {} )

   kangaroo = apply_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ),
   ).fetchone()

   assert kangaroo is not None
   assert kangaroo[ 'COVERED_BY_TALK' ] == 0


def Test_Apply_TestMissingAttractionSchedule_ExpectSkip(
      apply_coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_20,
         arrival_time=TIME_9_00_AM,
         departure_time=TIME_5_00_PM,
         attraction_rows=[],
      ) )

   covered = AttractionAnimalCoverer.keys_to_cover(
      apply_coverer_conn,
      [ KANGAROO_WALK_THRU ],
      [ UNCOVERED_KANGAROO_ROW ],
   )

   AttractionAnimalCoverer.apply( apply_coverer_conn, covered )

   kangaroo = apply_coverer_conn.execute(
      """   SELECT COVERED_BY_TALK, START_TIME
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ),
   ).fetchone()

   assert kangaroo is not None
   assert kangaroo[ 'COVERED_BY_TALK' ] == 0
   assert kangaroo[ 'START_TIME' ] is None


def Test_KeysToCover_TestLinkWithoutMatchingAnimal_ExpectEmpty(
      coverer_conn: sqlite3.Connection ) -> None:
   covered = AttractionAnimalCoverer.keys_to_cover(
      coverer_conn,
      [ KANGAROO_WALK_THRU ],
      [ TIGER_ROW ] )

   assert covered == {}


def Test_RestoreAfterRemoved_TestMissingDuration_ExpectCleared(
      coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: None )

   cur = coverer_conn.cursor()
   restored = AttractionAnimalCoverer.restore_after_removed(
      cur,
      coverer_conn,
      attraction_name=KANGAROO_WALK_THRU,
      attraction_block=TimeBlock(
         start_seconds=11 * 3600,
         end_seconds=11 * 3600 + 30 * 60 ),
      animal_rows=[ KANGAROO_ROW ] )
   coverer_conn.commit()
   cur.close()

   row = coverer_conn.execute(
      """   SELECT START_TIME, END_TIME, COVERED_BY_TALK
            FROM ItineraryAnimal
            WHERE SPECIES = ?
              AND EXHIBIT = ?;
      """,
      ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ),
   ).fetchone()

   assert restored.animals == []
   assert restored.replacement_end_seconds is None
   assert row is not None
   assert row[ 'START_TIME' ] is None
   assert row[ 'END_TIME' ] is None


def Test_UncoverForRemoved_TestCoveredAnimal_ExpectDefaultDuration(
      coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 8 * 60 )

   animals = [
      AnimalDiff(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         old_likelihood=None,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]
   removed = [
      ItineraryAttractionRecord(
         attraction=KANGAROO_WALK_THRU,
         old_likelihood=None,
         new_likelihood=100,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]

   result = AttractionAnimalCoverer.uncover_for_removed(
      coverer_conn,
      animals,
      removed )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time == TIME_11_00_AM
   assert result[ Position.FIRST ].end_time == DateValues.display_time_string( time( 11, 8 ) )


def Test_UncoverForRemoved_TestMissingDuration_ExpectClearedTimes(
      coverer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_animal_coverer.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: None )

   animals = [
      AnimalDiff(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         old_likelihood=None,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]
   removed = [
      ItineraryAttractionRecord(
         attraction=KANGAROO_WALK_THRU,
         old_likelihood=None,
         new_likelihood=100,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]

   result = AttractionAnimalCoverer.uncover_for_removed(
      coverer_conn,
      animals,
      removed )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time is None
   assert result[ Position.FIRST ].end_time is None


def Test_UncoverForRemoved_TestInvalidAttractionTimes_ExpectUncoverOnly(
      coverer_conn: sqlite3.Connection ) -> None:

   animals = [
      AnimalDiff(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         old_likelihood=None,
         new_likelihood=100,
         covered_by_talk=True,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]
   removed = [
      ItineraryAttractionRecord(
         attraction=KANGAROO_WALK_THRU,
         old_likelihood=None,
         new_likelihood=100,
         start_time=None,
         end_time=None ),
   ]

   result = AttractionAnimalCoverer.uncover_for_removed(
      coverer_conn,
      animals,
      removed )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time is None
   assert result[ Position.FIRST ].end_time is None


def Test_RestoreAfterRemoved_TestUncoveredAnimal_ExpectSkipped(
      coverer_conn: sqlite3.Connection ) -> None:
   uncovered = ItineraryAnimalRecord(
      species=WESTERN_GREY_KANGAROO,
      exhibit=AUSTRALASIA_OUTDOOR,
      covered_by_talk=False,
      start_time=TIME_11_00_AM,
      end_time=TIME_11_30_AM,
   )
   cur = coverer_conn.cursor()
   restored = AttractionAnimalCoverer.restore_after_removed(
      cur,
      coverer_conn,
      attraction_name=KANGAROO_WALK_THRU,
      attraction_block=TimeBlock(
         start_seconds=11 * 3600,
         end_seconds=11 * 3600 + 30 * 60 ),
      animal_rows=[ uncovered ] )
   cur.close()

   assert restored.animals == []
   assert restored.replacement_end_seconds is None


def Test_UncoverForRemoved_TestUncoveredAnimal_ExpectUnchanged(
      coverer_conn: sqlite3.Connection ) -> None:

   animals = [
      AnimalDiff(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         old_likelihood=None,
         new_likelihood=100,
         covered_by_talk=False,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]
   removed = [
      ItineraryAttractionRecord(
         attraction=KANGAROO_WALK_THRU,
         old_likelihood=None,
         new_likelihood=100,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ]

   result = AttractionAnimalCoverer.uncover_for_removed(
      coverer_conn,
      animals,
      removed )

   assert result[ Position.FIRST ].covered_by_talk is False
   assert result[ Position.FIRST ].start_time == TIME_11_00_AM
   assert result[ Position.FIRST ].end_time == TIME_11_30_AM


def Test_MergeKeys_TestMultipleMaps_ExpectUnion() -> None:
   merged = AttractionAnimalCoverer.merge_keys(
      { ( 'a', 'b', None ): 'one' },
      { ( 'c', 'd', None ): 'two', ( 'a', 'b', None ): 'again' },
   )

   assert merged == { ( 'a', 'b', None ), ( 'c', 'd', None ) }


def Test_SpeciesExhibitKey_TestLinkedAnimal_ExpectKey() -> None:
   record = AttractionAnimalRecord(
      attraction=KANGAROO_WALK_THRU,
      species=WESTERN_GREY_KANGAROO,
      exhibit=AUSTRALASIA_OUTDOOR )

   assert record.species_exhibit_key() == SpeciesExhibitKey.from_values(
      WESTERN_GREY_KANGAROO,
      AUSTRALASIA_OUTDOOR )
