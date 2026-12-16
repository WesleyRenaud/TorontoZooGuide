from __future__ import annotations

import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.attraction_also_transportation_provider import AttractionAlsoTransportationProvider
from api.shared.enums.transportation_name import TransportationName


ATTRACTION_SCHEMA = """
CREATE TABLE Attraction (
   NAME                                 TEXT        NOT NULL PRIMARY KEY,
   IS_ALSO_TRANSPORTATION               INTEGER     NOT NULL DEFAULT 0
);
"""

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL


@pytest.fixture
def attraction_conn() -> sqlite3.Connection:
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


def Test_AttractionIsAlsoTransportation_TestZoomobile_ExpectTrue(
      attraction_conn: sqlite3.Connection ) -> None:
   attraction = TransportationName.ZOOMOBILE

   is_also_transportation = AttractionAlsoTransportationProvider.attraction_is_also_transportation(
      attraction_conn,
      attraction )

   assert is_also_transportation is True


def Test_AttractionIsAlsoTransportation_TestCarousel_ExpectFalse(
      attraction_conn: sqlite3.Connection ) -> None:
   attraction = CAROUSEL

   is_also_transportation = AttractionAlsoTransportationProvider.attraction_is_also_transportation(
      attraction_conn,
      attraction )

   assert is_also_transportation is False


def Test_AttractionIsAlsoTransportation_TestMissingAttraction_ExpectFalse(
      attraction_conn: sqlite3.Connection ) -> None:
   attraction = 'Missing Attraction'

   is_also_transportation = AttractionAlsoTransportationProvider.attraction_is_also_transportation(
      attraction_conn,
      attraction )

   assert is_also_transportation is False


def Test_FetchAlsoTransportationAttractionNames_TestOwnedRows_ExpectZoomobileOnly(
      attraction_conn: sqlite3.Connection ) -> None:
   names = AttractionAlsoTransportationProvider.fetch_also_transportation_attraction_names(
      attraction_conn )

   assert names == { TransportationName.ZOOMOBILE }
