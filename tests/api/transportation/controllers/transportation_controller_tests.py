from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.json_handler_test_double import JsonHandlerTestDouble
from api_test_support.patch_coordinator import patch_coordinator_with_stub
from api_test_support.post_handler import make_handler
from api_test_support.post_handler import response_json
from api_test_support.stub_transportation_coordinator import StubTransportationCoordinator
from api_test_support.test_places import TestPlaces
import pytest

from api import database_connection_provider as connection
import api.http_request_handler as server
from api.models.active_transportation_route import ActiveTransportationRoute
from api.models.transportation import Transportation
from api.models.transportation_station import TransportationStation
import api.request_connection_provider as request_connection
from api.shared.date_values import DateValues
from api.shared.enums.api_error_type import ApiErrorType
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName
from api.transportation.controllers.transportation_controller import TransportationController
from api.transportation.coordinators.transportation_coordinator import TransportationCoordinator
from api.types import Types


STATION_NAME = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
ROUTE_NAME = 'summer'
VISIT_MONTH = 'June'
VISIT_DAY = 15
VISIT_YEAR = 2026
CLOSURE_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
CLOSURE_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
CLOSURE_MESSAGE = 'Closed.'


def _sample_transportation() -> Transportation:
   return Transportation(
      name=TransportationName.ZOOMOBILE,
      open_time=DateValues.display_time_string( time( 10, 0 ) ),
      close_time=DateValues.display_time_string( time( 16, 0 ) ) )


def _sample_route() -> ActiveTransportationRoute:
   return ActiveTransportationRoute(
      route=ROUTE_NAME,
      route_source='seasonal',
      transportation_stations=[
         TransportationStation(
            name=STATION_NAME,
            description='Station',
            x_coord=1.0,
            y_coord=2.0 )
      ] )


@pytest.fixture
def stub_transportation_coordinator( monkeypatch: pytest.MonkeyPatch ) -> StubTransportationCoordinator:
   StubTransportationCoordinator.instances = []
   StubTransportationCoordinator.default_success = True
   stub = StubTransportationCoordinator(
      transportations=[ _sample_transportation() ],
      transportation_routes=[ { 'name': ROUTE_NAME } ],
      transportation_route=_sample_route(),
      transportation_station_names=[ STATION_NAME ],
      closed_transportation_station_names=[ STATION_NAME ] )

   monkeypatch.setattr( connection.DatabaseConnectionProvider, 'open', lambda db_path='animals.db': None )

   def stub_set_connection( conn: Types.Connection | None ) -> None:
      return None

   def stub_clear_connection() -> None:
      if StubTransportationCoordinator.instances:
         StubTransportationCoordinator.instances[ Position.LAST ].closed = True

   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'set', stub_set_connection )
   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'clear', stub_clear_connection )
   patch_coordinator_with_stub( monkeypatch, TransportationCoordinator, stub )

   return stub


def Test_GetTransportationNames_TestHttpRequest_ExpectReturnsTransportationNames(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler( '/get-transportation-names', {} )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.statuses == [ 200 ]
   assert response_json( handler ) == {
      'transportations': [ TransportationName.ZOOMOBILE ],
   }
   assert stub_transportation_coordinator.calls == [ ( 'get_transportation_names', {} ) ]


def Test_GetTransportations_TestHttpRequest_ExpectMapsVisitDateAndReturnsTransportations(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   transportation = _sample_transportation()
   handler = make_handler(
      '/get-transportations',
      {
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   assert result[ 'transportations' ] == [ transportation.to_dict() ]


def Test_GetTransportationRoutes_TestDirectCall_ExpectWritesRoutesFromCoordinator(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = JsonHandlerTestDouble()

   TransportationController.get_transportation_routes( handler )

   assert handler.statuses == [ 200 ]
   assert handler.json_response() == {
      'transportations': [ { 'name': ROUTE_NAME } ],
   }


def Test_GetTransportationRoute_TestHttpRequest_ExpectMapsRouteRequestAndReturnsRoute(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   route = _sample_route()
   handler = make_handler(
      '/get-transportation-route',
      {
         'transportationRoute': ROUTE_NAME,
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
         'transportationStationsToInclude': [ STATION_NAME ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   assert result == route.to_dict()
   assert stub_transportation_coordinator.calls[ Position.LAST ] == (
      'get_transportation_route',
      {
         'route': ROUTE_NAME,
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
         'transportation_stations_to_include': [ STATION_NAME ],
         'transportation': TransportationName.ZOOMOBILE,
      }
   )


def Test_GetTransportationStationNames_TestHttpRequest_ExpectDefaultsTransportationName(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler( '/get-transportation-station-names', {} )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'transportation_stations' ] == [ STATION_NAME ]
   assert stub_transportation_coordinator.calls[ Position.LAST ] == (
      'get_transportation_station_names',
      { 'transportation': TransportationName.ZOOMOBILE },
   )


def Test_GetClosedTransportationStationOptions_TestDirectCall_ExpectWritesStationsFromCoordinator(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = JsonHandlerTestDouble()

   TransportationController.get_closed_transportation_station_options( handler )

   assert handler.statuses == [ 200 ]
   assert handler.json_response() == {
      'transportation_stations': [ STATION_NAME ],
   }
   assert stub_transportation_coordinator.calls == [
      ( 'get_closed_transportation_station_options', { 'transportation': TransportationName.ZOOMOBILE } ),
   ]


def Test_GetClosedTransportationStationOptions_TestHttpRequest_ExpectWritesStationsFromCoordinator(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler( '/get-closed-transportation-station-options', {} )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.statuses == [ 200 ]
   assert response_json( handler ) == {
      'transportation_stations': [ STATION_NAME ],
   }
   assert stub_transportation_coordinator.calls == [
      ( 'get_closed_transportation_station_options', { 'transportation': TransportationName.ZOOMOBILE } ),
   ]


def Test_GetClosedTransportationStationOptions_TestExplicitTransportation_ExpectPassesTransportation(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler(
      '/get-closed-transportation-station-options',
      { 'transportation': 'Shuttle' },
   )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.statuses == [ 200 ]
   assert response_json( handler ) == {
      'transportation_stations': [ STATION_NAME ],
   }
   assert stub_transportation_coordinator.calls == [
      ( 'get_closed_transportation_station_options', { 'transportation': 'Shuttle' } ),
   ]


def Test_SetTransportationStationClosed_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler(
      '/set-transportation-station-closed',
      {
         'transportationStation': STATION_NAME,
         'startDate': CLOSURE_START_DATE,
         'endDate': CLOSURE_END_DATE,
         'message': CLOSURE_MESSAGE,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_transportation_coordinator.calls[ Position.LAST ] == (
      'set_transportation_station_as_closed',
      {
         'transportation_station': STATION_NAME,
         'start_date': CLOSURE_START_DATE,
         'end_date': CLOSURE_END_DATE,
         'message': CLOSURE_MESSAGE,
         'transportation': TransportationName.ZOOMOBILE,
      }
   )
   assert result[ 'success' ] is True


def Test_SetTransportationStationClosed_TestHttpRequest_ExpectCouldNotSetClosedApiError(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   StubTransportationCoordinator.default_success = False
   handler = make_handler(
      '/set-transportation-station-closed',
      { 'transportationStation': STATION_NAME }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_SET_CLOSED.value


def Test_SetTransportationStationOpen_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler(
      '/set-transportation-station-open',
      { 'transportationStation': STATION_NAME }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_transportation_coordinator.calls[ Position.LAST ] == (
      'set_transportation_station_as_open',
      {
         'transportation_station': STATION_NAME,
         'transportation': TransportationName.ZOOMOBILE,
      }
   )
   assert result[ 'success' ] is True


def Test_SetTransportationStationOpen_TestHttpRequest_ExpectCouldNotSetOpenApiError(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   StubTransportationCoordinator.default_success = False
   handler = make_handler(
      '/set-transportation-station-open',
      { 'transportationStation': STATION_NAME }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_SET_OPEN.value


def Test_SetCurrentTransportationRoute_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   handler = make_handler(
      '/set-current-transportation-route',
      {
         'route': 'winter',
         'startDate': CLOSURE_START_DATE,
         'endDate': CLOSURE_END_DATE,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_transportation_coordinator.calls[ Position.LAST ] == (
      'set_current_transportation_route',
      {
         'route': 'winter',
         'start_date': CLOSURE_START_DATE,
         'end_date': CLOSURE_END_DATE,
         'transportation': TransportationName.ZOOMOBILE,
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'route' ] == 'winter'


def Test_SetCurrentTransportationRoute_TestHttpRequest_ExpectCouldNotSetTransportationRouteApiError(
      stub_transportation_coordinator: StubTransportationCoordinator ) -> None:
   StubTransportationCoordinator.default_success = False
   handler = make_handler(
      '/set-current-transportation-route',
      { 'route': 'winter' }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_SET_TRANSPORTATION_ROUTE.value
   assert result.get( 'apiErrorParams' ) == { 'route': 'winter' }
