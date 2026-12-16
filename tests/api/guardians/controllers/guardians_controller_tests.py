from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.json_handler_test_double import JsonHandlerTestDouble
from api_test_support.patch_coordinator import patch_coordinator_with_stub
from api_test_support.post_handler import make_handler
from api_test_support.post_handler import response_json
from api_test_support.stub_guardians_coordinator import StubGuardiansCoordinator
from api_test_support.test_places import TestPlaces
import pytest

from api import database_connection_provider as connection
from api.guardians.controllers.guardians_controller import GuardiansController
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.guardians.domain.guardians_talk_option import GuardiansTalkOption
import api.http_request_handler as server
from api.models.guardians_talk import GuardiansTalk
from api.models.scheduled_occurrence import ScheduledOccurrence
import api.request_connection_provider as request_connection
from api.shared.api_operation_failure import ApiOperationFailure
from api.shared.date_values import DateValues
from api.shared.enums.api_error_type import ApiErrorType
from api.shared.enums.opening_schedule_overlap_error_type import OpeningScheduleOverlapErrorType
from api.shared.enums.position import Position
from api.types import Types

TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_3_00_PM = DateValues.display_time_string( time( 15, 0 ) )

TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
VISIT_MONTH = 'June'
VISIT_DAY = 15
VISIT_YEAR = 2026
SCHEDULE_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
SCHEDULE_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
ADD_OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )

GUARDIANS_TALK_SCHEDULE_ROWS = [
   {
      'time': TIME_10_00,
      'monday': True,
      'tuesday': False,
      'wednesday': False,
      'thursday': False,
      'friday': False,
      'saturday': False,
      'sunday': False,
   },
   {
      'time': DateValues.time_key_string( time( 11, 0 ) ),
      'monday': False,
      'tuesday': False,
      'wednesday': True,
      'thursday': False,
      'friday': False,
      'saturday': False,
      'sunday': False,
   },
   {
      'time': DateValues.time_key_string( time( 12, 0 ) ),
      'monday': False,
      'tuesday': False,
      'wednesday': False,
      'thursday': False,
      'friday': True,
      'saturday': False,
      'sunday': False,
   },
]

GUARDIANS_TALK_SCHEDULE_BODY = {
   'talk': TALK_NAME,
   'location': TALK_LOCATION,
   'startDate': SCHEDULE_START_DATE,
   'endDate': SCHEDULE_END_DATE,
   'scheduleRows': GUARDIANS_TALK_SCHEDULE_ROWS,
   'message': 'Schedule.',
}


def _sample_guardians_talk( *, start_time: str = TIME_10_00_AM ) -> GuardiansTalk:
   return GuardiansTalk(
      name=TALK_NAME,
      location=TALK_LOCATION,
      x_coord=1.0,
      y_coord=2.0,
      start_time=start_time )


def _sample_occurrence() -> ScheduledOccurrence:
   return ScheduledOccurrence( date=OCCURRENCE_DATE, time=TIME_10_00_AM )


@pytest.fixture
def stub_guardians_coordinator( monkeypatch: pytest.MonkeyPatch ) -> StubGuardiansCoordinator:
   StubGuardiansCoordinator.instances = []
   StubGuardiansCoordinator.default_success = True
   StubGuardiansCoordinator.default_failure = None
   stub = StubGuardiansCoordinator(
      guardians_talks=[
         _sample_guardians_talk( start_time=TIME_10_00_AM ),
         _sample_guardians_talk( start_time=TIME_11_00_AM ),
      ],
      guardians_talk_locations=[ TALK_LOCATION ],
      guardians_talk_names=[ TALK_NAME ],
      guardians_talk_names_at_location=[ GuardiansTalkOption( name=TALK_NAME ) ],
      guardians_talk_occurrences=[ _sample_occurrence() ],
      guardians_talk_schedule_times=[ TIME_10_00_AM, TIME_11_00_AM ] )

   monkeypatch.setattr( connection.DatabaseConnectionProvider, 'open', lambda db_path='animals.db': None )

   def stub_set_connection( conn: Types.Connection | None ) -> None:
      return None

   def stub_clear_connection() -> None:
      if StubGuardiansCoordinator.instances:
         StubGuardiansCoordinator.instances[ Position.LAST ].closed = True

   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'set', stub_set_connection )
   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'clear', stub_clear_connection )
   patch_coordinator_with_stub( monkeypatch, GuardiansCoordinator, stub )

   return stub


def Test_GetGuardiansTalks_TestHttpRequest_ExpectMapsVisitDateAndCollapsesSchedule(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/get-guardians-talks',
      {
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   assert stub_guardians_coordinator.calls == [
      (
         'get_guardians_talk_schedule',
         {
            'month': VISIT_MONTH,
            'day': VISIT_DAY,
            'year': VISIT_YEAR,
         }
      )
   ]
   assert len( result[ 'guardians_talks' ] ) == 1
   assert result[ 'guardians_talks' ][ Position.FIRST ][ 'name' ] == TALK_NAME
   assert result[ 'guardians_talks' ][ Position.FIRST ][ 'times' ] == [ TIME_10_00_AM, TIME_11_00_AM ]


def Test_GetGuardiansTalks_TestHttpRequest_ExpectOmittedYearPassesThrough(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/get-guardians-talks',
      {
         'month': VISIT_MONTH,
         'day': VISIT_DAY,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.errors == []
   assert (
      'get_guardians_talk_schedule',
      {
         'month': VISIT_MONTH,
         'day': VISIT_DAY,
         'year': None,
      },
   ) in stub_guardians_coordinator.calls


def Test_GetGuardiansTalkLocations_TestHttpRequest_ExpectReturnsLocations(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler( '/get-guardians-talk-locations', {} )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'guardians_talk_locations' ] == [ TALK_LOCATION ]


def Test_GetGuardiansTalkNames_TestHttpRequest_ExpectReturnsTalkNames(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler( '/get-guardians-talk-names', {} )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'guardians_talks' ] == [ TALK_NAME ]


def Test_GetGuardiansTalkNamesAtLocation_TestHttpRequest_ExpectMapsLocation(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/get-guardians-talk-names-at-location',
      { 'location': TALK_LOCATION }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'get_guardians_talk_names_at_location',
      { 'location': TALK_LOCATION },
   )
   assert result[ 'guardians_talks' ] == [
      { 'name': TALK_NAME, 'enclosure_names': [] },
   ]


def Test_GetGuardiansTalkScheduleOptions_TestHttpRequest_ExpectMapsLocation(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/get-guardians-talk-schedule-options',
      { 'location': TALK_LOCATION }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'get_guardians_talk_schedule_options',
      { 'location': TALK_LOCATION },
   )
   assert result[ 'guardians_talks' ] == [
      { 'name': TALK_NAME, 'enclosure_names': [] },
   ]


def Test_GetGuardiansTalkScheduleLocationOptions_TestDirectCall_ExpectWritesLocationsFromCoordinator(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = JsonHandlerTestDouble()

   GuardiansController.get_guardians_talk_schedule_location_options( handler )

   assert handler.statuses == [ 200 ]
   assert handler.json_response() == {
      'guardians_talk_locations': [ TALK_LOCATION ],
   }
   assert stub_guardians_coordinator.calls == [
      ( 'get_guardians_talk_schedule_location_options', {} )
   ]


def Test_GetGuardiansTalkScheduleLocationOptions_TestHttpRequest_ExpectWritesLocationsFromCoordinator(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler( '/get-guardians-talk-schedule-location-options', {} )

   server.HttpRequestHandler.do_POST( handler )

   assert handler.statuses == [ 200 ]
   assert response_json( handler ) == {
      'guardians_talk_locations': [ TALK_LOCATION ],
   }
   assert stub_guardians_coordinator.calls == [
      ( 'get_guardians_talk_schedule_location_options', {} )
   ]


def Test_GetGuardiansTalkOccurrences_TestHttpRequest_ExpectMapsTalkAndLocation(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   occurrence = _sample_occurrence()
   handler = make_handler(
      '/get-guardians-talk-occurrences',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'talk' ] == TALK_NAME
   assert result[ 'location' ] == TALK_LOCATION
   assert result[ 'occurrences' ] == [ occurrence.to_dict() ]


def Test_SetGuardiansTalkSchedule_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler( '/set-guardians-talk-schedule', GUARDIANS_TALK_SCHEDULE_BODY )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'set_guardians_talk_schedule',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'enclosure_name': None,
         'start_date': SCHEDULE_START_DATE,
         'end_date': SCHEDULE_END_DATE,
         'schedule_rows': GUARDIANS_TALK_SCHEDULE_ROWS,
         'message': 'Schedule.',
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'talk' ] == TALK_NAME
   assert result[ 'location' ] == TALK_LOCATION
   assert result[ 'startDate' ] == SCHEDULE_START_DATE
   assert result[ 'endDate' ] == SCHEDULE_END_DATE


def Test_SetGuardiansTalkSchedule_TestHttpRequest_ExpectOverlappingScheduleErrorType(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   StubGuardiansCoordinator.default_success = False
   handler = make_handler( '/set-guardians-talk-schedule', GUARDIANS_TALK_SCHEDULE_BODY )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'success' ] is False
   assert result[ 'errorType' ] == OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE.value
   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_SET_GUARDIANS_TALK_SCHEDULE.value


@pytest.mark.parametrize(
   'path, expected_method',
   [
      (
         '/replace-guardians-talk-schedule-overlaps',
         'replace_guardians_talk_schedule_overlaps'
      ),
      (
         '/trim-guardians-talk-schedule-overlaps',
         'trim_guardians_talk_schedule_overlaps'
      ),
   ]
)
def Test_GuardiansTalkScheduleOverlapResolution_TestHttpRequest_ExpectMapsPayload(
      stub_guardians_coordinator: StubGuardiansCoordinator,
      path: str,
      expected_method: str ) -> None:
   handler = make_handler( path, GUARDIANS_TALK_SCHEDULE_BODY )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      expected_method,
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'enclosure_name': None,
         'start_date': SCHEDULE_START_DATE,
         'end_date': SCHEDULE_END_DATE,
         'schedule_rows': GUARDIANS_TALK_SCHEDULE_ROWS,
         'message': 'Schedule.',
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'talk' ] == TALK_NAME
   assert result[ 'location' ] == TALK_LOCATION


def Test_GetGuardiansTalkScheduleTimes_TestHttpRequest_ExpectMapsTalkAndLocation(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/get-guardians-talk-schedule-times',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'talk' ] == TALK_NAME
   assert result[ 'location' ] == TALK_LOCATION
   assert result[ 'times' ] == [ TIME_10_00_AM, TIME_11_00_AM ]


def Test_EndGuardiansTalkSchedule_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/end-guardians-talk-schedule',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'endDate': SCHEDULE_END_DATE,
         'times': [ TIME_10_00 ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'end_guardians_talk_schedule',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'enclosure_name': None,
         'schedule_end_date': SCHEDULE_END_DATE,
         'talk_times': [ TIME_10_00 ],
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'endDate' ] == SCHEDULE_END_DATE


def Test_EndGuardiansTalkSchedule_TestHttpRequest_ExpectCouldNotEndScheduleApiError(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   StubGuardiansCoordinator.default_success = False
   handler = make_handler(
      '/end-guardians-talk-schedule',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'endDate': SCHEDULE_END_DATE,
         'times': [ TIME_10_00 ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'success' ] is False
   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_END_GUARDIANS_TALK_SCHEDULE.value


def Test_CancelGuardiansTalkOccurrence_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/cancel-guardians-talk-occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': OCCURRENCE_DATE,
         'times': [ TIME_10_00_AM ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'cancel_guardians_talk_occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'enclosure_name': None,
         'date': OCCURRENCE_DATE,
         'talk_times': [ TIME_10_00_AM ],
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'date' ] == OCCURRENCE_DATE
   assert result[ 'times' ] == [ TIME_10_00_AM ]


def Test_CancelGuardiansTalkOccurrence_TestHttpRequest_ExpectCouldNotCancelApiError(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   StubGuardiansCoordinator.default_success = False
   handler = make_handler(
      '/cancel-guardians-talk-occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': OCCURRENCE_DATE,
         'times': [ TIME_10_00_AM ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'success' ] is False
   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_CANCEL_GUARDIANS_TALK_OCCURRENCE.value


def Test_AddGuardiansTalkOccurrence_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   handler = make_handler(
      '/add-guardians-talk-occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': ADD_OCCURRENCE_DATE,
         'times': [ TIME_3_00_PM ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_guardians_coordinator.calls[ Position.LAST ] == (
      'add_guardians_talk_occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'enclosure_name': None,
         'date': ADD_OCCURRENCE_DATE,
         'talk_times': [ TIME_3_00_PM ],
      }
   )
   assert result[ 'success' ] is True
   assert result[ 'date' ] == ADD_OCCURRENCE_DATE
   assert result[ 'times' ] == [ TIME_3_00_PM ]


def Test_AddGuardiansTalkOccurrence_TestHttpRequest_ExpectAppliesCoordinatorFailure(
      stub_guardians_coordinator: StubGuardiansCoordinator ) -> None:
   StubGuardiansCoordinator.default_failure = ApiOperationFailure(
      error_type=ApiErrorType.GUARDIANS_TALK_OCCURRENCE_ALREADY_EXISTS,
      params={
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': ADD_OCCURRENCE_DATE,
         'talkTime': TIME_3_00_PM,
      } )
   handler = make_handler(
      '/add-guardians-talk-occurrence',
      {
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': ADD_OCCURRENCE_DATE,
         'times': [ TIME_3_00_PM ],
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'success' ] is False
   assert result[ 'apiErrorType' ] == ApiErrorType.GUARDIANS_TALK_OCCURRENCE_ALREADY_EXISTS.value
