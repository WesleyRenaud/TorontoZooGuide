from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName
from api.transportation.data_access.transportation_station_status_provider import TransportationStationStatusProvider
from api.transportation.status.transportation_station_closed_status import TransportationStationClosedStatus


STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
OTHER_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
CLOSED_MESSAGE = 'Station closed.'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )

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
def transportation_station_status_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( TRANSPORTATION_STATION_STATUS_SCHEMA )

   yield conn

   conn.close()


def Test_FetchTransportationStationStatusRecords_TestEmpty_ExpectEmptyList(
      transportation_station_status_conn: sqlite3.Connection ) -> None:
   transportation_station_status_records = TransportationStationStatusProvider.fetch_transportation_station_status_records(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE )

   assert transportation_station_status_records == []


def Test_SaveClosedStatus_TestNewStation_ExpectPersistsAndFetches(
      transportation_station_status_conn: sqlite3.Connection ) -> None:
   result = TransportationStationStatusProvider.save_transportation_station_closed_status(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE,
      TransportationStationClosedStatus(
         transportation_station=STATION,
         start_date=START_DATE,
         end_date=END_DATE,
         message=CLOSED_MESSAGE ) )

   assert result is True

   records = TransportationStationStatusProvider.fetch_transportation_station_status_records(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE )

   assert len( records ) == 1
   assert records[ Position.FIRST ].station == STATION
   assert records[ Position.FIRST ].is_closed == 1
   assert records[ Position.FIRST ].closed_message == CLOSED_MESSAGE
   assert records[ Position.FIRST ].closed_start == START_DATE
   assert records[ Position.FIRST ].closed_end == END_DATE


def Test_SaveOpenStatus_TestClosedStation_ExpectDeletesRow(
      transportation_station_status_conn: sqlite3.Connection ) -> None:
   TransportationStationStatusProvider.save_transportation_station_closed_status(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE,
      TransportationStationClosedStatus(
         transportation_station=STATION,
         start_date=START_DATE,
         end_date=END_DATE,
         message=CLOSED_MESSAGE ) )
   TransportationStationStatusProvider.save_transportation_station_closed_status(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE,
      TransportationStationClosedStatus(
         transportation_station=OTHER_STATION,
         start_date=START_DATE,
         end_date=END_DATE,
         message=CLOSED_MESSAGE ) )

   result = TransportationStationStatusProvider.save_transportation_station_open_status(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE,
      STATION )

   assert result is True

   records = TransportationStationStatusProvider.fetch_transportation_station_status_records(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE )

   assert [ record.station for record in records ] == [ OTHER_STATION ]


def Test_SaveOpenStatus_TestMissingStation_ExpectFalse(
      transportation_station_status_conn: sqlite3.Connection ) -> None:
   result = TransportationStationStatusProvider.save_transportation_station_open_status(
      transportation_station_status_conn,
      TransportationName.ZOOMOBILE,
      STATION )

   assert result is False
