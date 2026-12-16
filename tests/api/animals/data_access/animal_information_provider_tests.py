from __future__ import annotations

import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_information_provider import AnimalInformationProvider

BEST_IN_MORNING = 'Best in morning.'
CUBS_STAY_WITH_MOTHER = 'Cubs stay with mother.'
LARGE_ORANGE_CAT_WITH_STRIPES = 'Large orange cat with stripes.'
LOOK_FOR_STRIPED_COATS = 'Look for striped coats.'
MORE_ACTIVE_IN_COOL_WEATHER = 'More active in cool weather.'
OUTDOOR_YARDS_PREFERRED = 'Outdoor yards preferred.'
PANTHERA_TIGRIS_ALTAICA = 'Panthera tigris altaica'
RUSSIAN_FAR_EAST = 'Russian Far East.'
THICK_COAT = 'Thick coat.'
TWO_ADULTS_ON_EXHIBIT = 'Two adults on exhibit.'

SPECIES = TestPlaces.animals.AMUR_TIGER
OTHER_SPECIES = TestPlaces.animals.SNOW_LEOPARD
EXHIBIT = TestPlaces.exhibits.EURASIA_WILDS
OTHER_EXHIBIT = TestPlaces.exhibits.CANADIAN_DOMAIN

ANIMAL_INFORMATION_PROVIDER_SCHEMA = """
CREATE TABLE Animal (
   SPECIES                     TEXT NOT NULL PRIMARY KEY,
   LATIN_NAME                  TEXT,
   MIN_TEMPERATURE             INTEGER,
   GENERAL_VIEWING_TIPS        TEXT,
   SEASONAL_VIEWING_TIPS       TEXT,
   IDENTIFICATION              TEXT,
   HABITAT_AND_RANGE           TEXT,
   DIET_AND_FEEDING            TEXT,
   BEHAVIOUR_AND_SOCIAL_LIFE   TEXT,
   ADAPTATIONS                 TEXT,
   REPRODUCTION_AND_LIFE_CYCLE TEXT,
   ANIMALS_AT_THE_ZOO          TEXT
);

CREATE TABLE Enclosure (
   SPECIES                       TEXT NOT NULL,
   EXHIBIT                       TEXT NOT NULL,
   SEASONAL_VIEWING_SUMMARY      TEXT NOT NULL,
   SEASONAL_VIEWING_INFORMATION  TEXT,
   INCLUDE_ALL_VIEWING_SPOTS     INTEGER,
   PRIMARY KEY ( SPECIES, EXHIBIT )
);
"""


@pytest.fixture
def animal_information_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_INFORMATION_PROVIDER_SCHEMA )

   yield conn

   conn.close()


def _insert_animal(
      conn: sqlite3.Connection,
      *,
      species: str = SPECIES ) -> None:
   conn.execute(
      """   INSERT INTO Animal (
               SPECIES,
               LATIN_NAME,
               GENERAL_VIEWING_TIPS,
               SEASONAL_VIEWING_TIPS,
               IDENTIFICATION,
               HABITAT_AND_RANGE,
               DIET_AND_FEEDING,
               BEHAVIOUR_AND_SOCIAL_LIFE,
               ADAPTATIONS,
               REPRODUCTION_AND_LIFE_CYCLE,
               ANIMALS_AT_THE_ZOO
            ) VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         species,
         PANTHERA_TIGRIS_ALTAICA,
         LOOK_FOR_STRIPED_COATS,
         MORE_ACTIVE_IN_COOL_WEATHER,
         LARGE_ORANGE_CAT_WITH_STRIPES,
         RUSSIAN_FAR_EAST,
         'Meat.',
         'Solitary.',
         THICK_COAT,
         CUBS_STAY_WITH_MOTHER,
         TWO_ADULTS_ON_EXHIBIT,
      ),
   )


def _insert_enclosure(
      conn: sqlite3.Connection,
      *,
      species: str = SPECIES,
      exhibit: str = EXHIBIT ) -> None:
   conn.execute(
      """   INSERT INTO Enclosure (
               SPECIES,
               EXHIBIT,
               SEASONAL_VIEWING_SUMMARY,
               SEASONAL_VIEWING_INFORMATION,
               INCLUDE_ALL_VIEWING_SPOTS
            ) VALUES ( ?, ?, ?, ?, ? );
      """,
      (
         species,
         exhibit,
         BEST_IN_MORNING,
         OUTDOOR_YARDS_PREFERRED,
         1,
      ),
   )


def Test_FetchAnimalInformation_TestMissing_ExpectNone(
      animal_information_provider_conn: sqlite3.Connection ) -> None:
   animal_information = AnimalInformationProvider.fetch_animal_information(
      animal_information_provider_conn,
      SPECIES,
      EXHIBIT )

   assert animal_information is None


def Test_FetchAnimalInformation_TestWrongExhibit_ExpectNone(
      animal_information_provider_conn: sqlite3.Connection ) -> None:
   _insert_animal( animal_information_provider_conn )
   _insert_enclosure( animal_information_provider_conn )
   animal_information_provider_conn.commit()

   animal_information = AnimalInformationProvider.fetch_animal_information(
      animal_information_provider_conn,
      SPECIES,
      OTHER_EXHIBIT )

   assert animal_information is None


def Test_FetchAnimalInformation_TestMatching_ExpectMappedAnimal(
      animal_information_provider_conn: sqlite3.Connection ) -> None:
   _insert_animal( animal_information_provider_conn )
   _insert_enclosure( animal_information_provider_conn )
   _insert_animal( animal_information_provider_conn, species=OTHER_SPECIES )
   _insert_enclosure(
      animal_information_provider_conn,
      species=OTHER_SPECIES,
      exhibit=OTHER_EXHIBIT )
   animal_information_provider_conn.commit()

   animal = AnimalInformationProvider.fetch_animal_information(
      animal_information_provider_conn,
      SPECIES,
      EXHIBIT )

   assert animal is not None
   assert animal.species == SPECIES
   assert animal.latin_name == PANTHERA_TIGRIS_ALTAICA
   assert animal.general_viewing_tips == LOOK_FOR_STRIPED_COATS
   assert animal.seasonal_viewing_tips == MORE_ACTIVE_IN_COOL_WEATHER
   assert animal.identification == LARGE_ORANGE_CAT_WITH_STRIPES
   assert animal.habitat_and_range == RUSSIAN_FAR_EAST
   assert animal.diet_and_feeding == 'Meat.'
   assert animal.behaviour_and_life_cycle == 'Solitary.'
   assert animal.adaptations == THICK_COAT
   assert animal.reproduction_and_life_cycle == CUBS_STAY_WITH_MOTHER
   assert animal.animals_at_the_zoo == TWO_ADULTS_ON_EXHIBIT
   assert animal.exhibit == EXHIBIT
   assert animal.seasonal_viewing_summary == BEST_IN_MORNING
   assert animal.seasonal_viewing_information == OUTDOOR_YARDS_PREFERRED
