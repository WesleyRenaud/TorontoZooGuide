from __future__ import annotations

import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_enclosure_exhibit_name_provider import AnimalEnclosureExhibitNameProvider
from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit


LION = TestPlaces.animals.AFRICAN_LION
CAMEL = 'Bactrian Camel'
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
EURASIA = TestPlaces.exhibits.EURASIA_WILDS
CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN

ENCLOSURE_SCHEMA = """
CREATE TABLE Enclosure (
   SPECIES  TEXT NOT NULL,
   EXHIBIT  TEXT NOT NULL,
   PRIMARY KEY ( SPECIES, EXHIBIT )
);
"""


@pytest.fixture
def enclosure_exhibit_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ENCLOSURE_SCHEMA )

   yield conn

   conn.close()


def _insert_enclosure(
      conn: sqlite3.Connection,
      *,
      species: str,
      exhibit: str ) -> None:
   conn.execute(
      """   INSERT INTO Enclosure (
               SPECIES,
               EXHIBIT
            )
            VALUES ( ?, ? );
      """,
      ( species, exhibit ) )
   conn.commit()


def Test_FetchExhibitNamesForSpecies_TestEmpty_ExpectEmptyList(
      enclosure_exhibit_conn: sqlite3.Connection ) -> None:
   exhibit_names_for_species = AnimalEnclosureExhibitNameProvider.fetch_exhibit_names_for_species(
      enclosure_exhibit_conn,
      LION )

   assert exhibit_names_for_species == []


def Test_FetchExhibitNamesForSpecies_TestMultipleExhibits_ExpectSortedExhibits(
      enclosure_exhibit_conn: sqlite3.Connection ) -> None:
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=CAMEL,
      exhibit=EURASIA )
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=CAMEL,
      exhibit=CANADIAN_DOMAIN )
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=LION,
      exhibit=SAVANNA )

   exhibit_names_for_species = AnimalEnclosureExhibitNameProvider.fetch_exhibit_names_for_species(
      enclosure_exhibit_conn,
      CAMEL )

   assert exhibit_names_for_species == [ CANADIAN_DOMAIN, EURASIA ]


def Test_FetchExhibitNamesForSpecies_TestUniqueSpecies_ExpectSingleExhibit(
      enclosure_exhibit_conn: sqlite3.Connection ) -> None:
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=LION,
      exhibit=SAVANNA )

   exhibit_names_for_species = AnimalEnclosureExhibitNameProvider.fetch_exhibit_names_for_species(
      enclosure_exhibit_conn,
      LION )

   assert exhibit_names_for_species == [ SAVANNA ]


def Test_FetchAnimalSpeciesExhibits_TestMultipleSpecies_ExpectSpeciesExhibitPairs(
      enclosure_exhibit_conn: sqlite3.Connection ) -> None:
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=CAMEL,
      exhibit=EURASIA )
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=CAMEL,
      exhibit=CANADIAN_DOMAIN )
   _insert_enclosure(
      enclosure_exhibit_conn,
      species=LION,
      exhibit=SAVANNA )

   species_exhibits = AnimalEnclosureExhibitNameProvider.fetch_animal_species_exhibits(
      enclosure_exhibit_conn )

   assert species_exhibits == [
      AnimalSpeciesExhibit( species=LION, exhibit=SAVANNA ),
      AnimalSpeciesExhibit( species=CAMEL, exhibit=CANADIAN_DOMAIN ),
      AnimalSpeciesExhibit( species=CAMEL, exhibit=EURASIA ),
   ]
