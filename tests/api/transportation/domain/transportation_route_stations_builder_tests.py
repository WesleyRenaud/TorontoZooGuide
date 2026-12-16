from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.shared.date_values import DateValues
from api.transportation.data_access.transportation_station_record import TransportationStationRecord
from api.transportation.data_access.transportation_station_status_record import TransportationStationStatusRecord
from api.transportation.domain.transportation_route_stations_builder import TransportationRouteStationsBuilder
from api.transportation.domain.transportation_station_context import TransportationStationContext

AFRICA_STATION = 'Africa Station'
AMERICAS_STATION = 'Americas Station'
CLOSED_FOR_MAINTENANCE = 'Closed for maintenance.'
DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )
MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION

STATION_COORD = 0.0
VISIT_DATE = date( 2026, 6, 15 )
ROUTE_NAME = 'summer'


def _station_record( name: str ) -> TransportationStationRecord:
   return TransportationStationRecord(
      name=name,
      description=f'{ name } stop',
      x_coord=STATION_COORD,
      y_coord=STATION_COORD )


def _context(
      *,
      stations_on_route: list[ str ],
      transportation_stations_to_include: list[ str ] | None = None ) -> TransportationStationContext:
   return TransportationStationContext(
      route=ROUTE_NAME,
      stations_on_route=stations_on_route,
      target_date=VISIT_DATE,
      transportation_stations_to_include=transportation_stations_to_include or [] )


def Test_ResolveTransportationStationContext_TestVisitDate_ExpectNormalizedContext() -> None:
   context = TransportationRouteStationsBuilder.resolve_transportation_station_context(
      route=ROUTE_NAME,
      stations_on_route=[ AFRICA_STATION ],
      year=2026,
      month=6,
      day=15,
      transportation_stations_to_include=[ AMERICAS_STATION ] )

   assert context.route == ROUTE_NAME
   assert context.target_date == VISIT_DATE
   assert context.stations_on_route == [ AFRICA_STATION ]
   assert context.transportation_stations_to_include == [ AMERICAS_STATION ]


def Test_IsTransportationStationOnRoute_TestIncludedOffRouteStation_ExpectTrue() -> None:
   station_record = _station_record( AMERICAS_STATION )
   context = _context(
      stations_on_route=[ AFRICA_STATION ],
      transportation_stations_to_include=[ AMERICAS_STATION ] )

   flag = TransportationRouteStationsBuilder.is_transportation_station_on_route(
      station_record,
      context )

   assert flag


def Test_IsTransportationStationClosed_TestActiveClosure_ExpectTrue() -> None:
   status_records = [
      TransportationStationStatusRecord(
         station=AFRICA_STATION,
         closed_start=DATE_2026_06_01,
         closed_end=DATE_2026_06_30,
         is_closed=True,
         closed_message=CLOSED_FOR_MAINTENANCE ),
   ]

   flag = TransportationRouteStationsBuilder.is_transportation_station_closed(
      status_records,
      VISIT_DATE )

   assert flag


def Test_BuildRouteTransportationStations_TestClosedOnRouteStation_ExpectExcluded() -> None:
   station_records = [
      _station_record( AFRICA_STATION ),
      _station_record( AMERICAS_STATION ),
   ]
   status_records = [
      TransportationStationStatusRecord(
         station=AFRICA_STATION,
         closed_start=DATE_2026_06_01,
         closed_end=DATE_2026_06_30,
         is_closed=True,
         closed_message=CLOSED_FOR_MAINTENANCE ),
   ]
   context = _context( stations_on_route=[ AFRICA_STATION, AMERICAS_STATION ] )

   stations = TransportationRouteStationsBuilder.build_route_transportation_stations(
      station_records,
      status_records,
      context )

   assert [ station.name for station in stations ] == [ AMERICAS_STATION ]


def Test_BuildRouteTransportationStations_TestWinterRouteStationList_ExpectOffRouteStationExcluded() -> None:
   station_records = [
      _station_record( TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION ),
      _station_record( MAIN_ZOOMOBILE_STATION ),
   ]
   context = _context( stations_on_route=[ MAIN_ZOOMOBILE_STATION ] )

   stations = TransportationRouteStationsBuilder.build_route_transportation_stations(
      station_records,
      [],
      context )

   assert [ station.name for station in stations ] == [ MAIN_ZOOMOBILE_STATION ]
