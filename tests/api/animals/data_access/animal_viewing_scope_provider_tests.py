from __future__ import annotations

import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_viewing_scope_provider import AnimalViewingScopeProvider
from api.animals.domain.animal_viewing_scope import AnimalViewingScope

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN
FEMALE_HERD = 'Female Herd'
MALE_HERD = 'Male Herd'
WOOD_BISON = 'Wood Bison'

ENCLOSURE_VIEWING_SCHEMA = """
CREATE TABLE EnclosureViewing (
   SPECIES          TEXT NOT NULL,
   EXHIBIT          TEXT NOT NULL,
   NAME             TEXT,
   ENCLOSURE_TYPE   TEXT NOT NULL
);
"""


@pytest.fixture
def viewing_scope_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ENCLOSURE_VIEWING_SCHEMA )

   yield conn

   conn.close()


def Test_FetchAnimalViewingScopes_TestNoRows_ExpectEmptyList(
      viewing_scope_conn: sqlite3.Connection ) -> None:
   animal_viewing_scopes = AnimalViewingScopeProvider.fetch_animal_viewing_scopes(
      viewing_scope_conn,
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
   )

   assert animal_viewing_scopes == []


def Test_FetchAnimalViewingScopes_TestNamedAndUnnamed_ExpectSortedNames(
      viewing_scope_conn: sqlite3.Connection ) -> None:
   viewing_scope_conn.executemany(
      """   INSERT INTO EnclosureViewing (
               SPECIES,
               EXHIBIT,
               NAME,
               ENCLOSURE_TYPE
            )
            VALUES ( ?, ?, ?, ? );
      """,
      [
         ( WOOD_BISON, CANADIAN_DOMAIN, FEMALE_HERD, TestPlaces.enclosures.OUTDOOR ),
         ( WOOD_BISON, CANADIAN_DOMAIN, MALE_HERD, TestPlaces.enclosures.OUTDOOR ),
         ( AFRICAN_LION, AFRICA_SAVANNA, None, TestPlaces.enclosures.OUTDOOR ),
      ],
   )
   viewing_scope_conn.commit()

   animal_viewing_scopes = AnimalViewingScopeProvider.fetch_animal_viewing_scopes(
      viewing_scope_conn,
      species=WOOD_BISON,
      exhibit=CANADIAN_DOMAIN,
   )

   assert animal_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( FEMALE_HERD ),
      AnimalViewingScope.from_enclosure_name( MALE_HERD ),
   ]
   animal_viewing_scopes = AnimalViewingScopeProvider.fetch_animal_viewing_scopes(
      viewing_scope_conn,
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
   )

   assert animal_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( None ),
   ]
