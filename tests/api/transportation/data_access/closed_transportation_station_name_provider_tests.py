from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.shared.enums.transportation_name import TransportationName
from api.transportation.data_access.closed_transportation_station_name_provider import ClosedTransportationStationNameProvider

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )
DATE_2026_09_30 = DateValues.date_key_string( date( 2026, 9, 30 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
AFRICA = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
EURASIA = TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION
MAIN = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
OTHER_TRANSPORTATION = 'Other'

TRANSPORTATION_STATION_STATUS_SCHEMA = """
CREATE TABLE TransportationStationStatus (
   TRANSPORTATION   TEXT NOT NULL,
   STATION          TEXT NOT NULL,
   IS_CLOSED        INTEGER NOT NULL,
   CLOSED_MESSAGE   TEXT,
   CLOSED_START     TEXT,
   CLOSED_END       TEXT,
   PRIMARY KEY ( TRANSPORTATION, STATION )
);
"""


@pytest.fixture
def closed_transportation_station_name_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( TRANSPORTATION_STATION_STATUS_SCHEMA )

   yield conn

   conn.close()


def _insert_status(
      conn: sqlite3.Connection,
      *,
      station: str,
      is_closed: int,
      start_date: str | None,
      end_date: str | None,
      transportation: str = TransportationName.ZOOMOBILE ) -> None:
   conn.execute(
      """   INSERT INTO TransportationStationStatus (
               TRANSPORTATION,
               STATION,
               IS_CLOSED,
               CLOSED_MESSAGE,
               CLOSED_START,
               CLOSED_END
            )
            VALUES ( ?, ?, ?, ?, ?, ? );
      """,
      (
         transportation,
         station,
         is_closed,
         'Station closed.',
         start_date,
         end_date,
      ) )
   conn.commit()


def Test_FetchClosedTransportationStationNames_TestEmpty_ExpectEmptyList(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == []


def Test_FetchClosedTransportationStationNames_TestCurrentAndFuture_ExpectDistinctSortedStations(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_transportation_station_name_conn,
      station=AFRICA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_status(
      closed_transportation_station_name_conn,
      station=EURASIA,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 10, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )

   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == [ AFRICA, EURASIA ]


def Test_FetchClosedTransportationStationNames_TestExpired_ExpectExcluded(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_transportation_station_name_conn,
      station=AFRICA,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == []


def Test_FetchClosedTransportationStationNames_TestEndingToday_ExpectIncluded(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_transportation_station_name_conn,
      station=AFRICA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == [ AFRICA ]


def Test_FetchClosedTransportationStationNames_TestOpenRow_ExpectExcluded(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_transportation_station_name_conn,
      station=MAIN,
      is_closed=0,
      start_date=DATE_2026_09_01,
      end_date=None )

   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == []


def Test_FetchClosedTransportationStationNames_TestOtherTransportation_ExpectExcluded(
      closed_transportation_station_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_transportation_station_name_conn,
      station=AFRICA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30,
      transportation=OTHER_TRANSPORTATION )

   closed_transportation_station_names = ClosedTransportationStationNameProvider.fetch_closed_transportation_station_names(
      closed_transportation_station_name_conn,
      TransportationName.ZOOMOBILE,
      TODAY )

   assert closed_transportation_station_names == []
