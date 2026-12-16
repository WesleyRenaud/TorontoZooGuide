from __future__ import annotations

import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.validation.itinerary_save_attraction_split_builder import ItinerarySaveAttractionSplitBuilder
from api.shared.enums.transportation_name import TransportationName


ATTRACTION_SCHEMA = """
CREATE TABLE Attraction (
   NAME                                 TEXT        NOT NULL PRIMARY KEY,
   IS_ALSO_TRANSPORTATION               INTEGER     NOT NULL DEFAULT 0
);
"""

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL


@pytest.fixture
def split_builder_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ATTRACTION_SCHEMA )
   conn.execute(
      'INSERT INTO Attraction ( NAME, IS_ALSO_TRANSPORTATION ) VALUES ( ?, 0 );',
      ( CAROUSEL, ) )
   conn.execute(
      'INSERT INTO Attraction ( NAME, IS_ALSO_TRANSPORTATION ) VALUES ( ?, 1 );',
      ( TransportationName.ZOOMOBILE, ) )
   conn.commit()

   yield conn

   conn.close()


def Test_SplitNames_TestMixedAttractions_ExpectPlainAndTransportationLists(
      split_builder_conn: sqlite3.Connection ) -> None:
   names = [ CAROUSEL, TransportationName.ZOOMOBILE, CAROUSEL ]

   plain_attractions, transportations = ItinerarySaveAttractionSplitBuilder.split_names(
      split_builder_conn,
      names )

   assert plain_attractions == [ CAROUSEL, CAROUSEL ]
   assert transportations == [ TransportationName.ZOOMOBILE ]


def Test_SplitNames_TestPlainAttractionsOnly_ExpectEmptyTransportations(
      split_builder_conn: sqlite3.Connection ) -> None:
   names = [ CAROUSEL ]

   plain_attractions, transportations = ItinerarySaveAttractionSplitBuilder.split_names(
      split_builder_conn,
      names )

   assert plain_attractions == names
   assert transportations == []
