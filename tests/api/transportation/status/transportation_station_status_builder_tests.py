from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from api.transportation.status.transportation_station_status_builder import TransportationStationStatusBuilder


STATION_NAME = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
CUSTOM_MESSAGE = 'Station closed for route maintenance.'


def Test_BuildTransportationStationClosedStatus_TestCustomMessage_ExpectMappedStatus() -> None:
   status = TransportationStationStatusBuilder.build_transportation_station_closed_status(
      transportation_station=STATION_NAME,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CUSTOM_MESSAGE )

   assert status.transportation_station == STATION_NAME
   assert status.start_date == START_DATE
   assert status.end_date == END_DATE
   assert status.message == CUSTOM_MESSAGE


def Test_BuildTransportationStationClosedStatus_TestMissingMessage_ExpectDefaultClosedMessage() -> None:
   status = TransportationStationStatusBuilder.build_transportation_station_closed_status(
      transportation_station=STATION_NAME,
      start_date=START_DATE,
      end_date=None,
      message='' )

   assert status.end_date is None
   assert status.message == AppStringProvider.format(
      'guestStatus.locations.temporarilyClosed',
      name=STATION_NAME )
