from __future__ import annotations

from datetime import date
from pathlib import Path

from api_test_support.json_handler_test_double import JsonHandlerTestDouble
from api_test_support.patch_coordinator import patch_coordinator_with_stub
from api_test_support.post_handler import make_handler
from api_test_support.post_handler import response_json
from api_test_support.stub_update_coordinator import StubUpdateCoordinator
import pytest

from api import database_connection_provider as connection
import api.http_request_handler as server
from api.models.update import Update
import api.request_connection_provider as request_connection
from api.shared.date_values import DateValues
from api.shared.enums.api_error_type import ApiErrorType
from api.shared.enums.position import Position
from api.types import Types
from api.updates.controllers.update_controller import UpdateController
from api.updates.coordinators.update_coordinator import UpdateCoordinator
from api.updates.domain.update_image_lookup import UpdateImageLookup
from tools.checks.asset_key_normalizer import AssetKeyNormalizer

DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
UPDATED_CALF_DETAILS = 'Updated calf details.'

UPDATE_TITLE = 'New baby giraffe'
UPDATE_DESCRIPTION = 'Come meet the new calf.'
UPDATE_TYPE = 'Animal Arrival'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
VISIT_MONTH = 'June'
VISIT_DAY = 15
VISIT_YEAR = 2026


def _sample_update() -> Update:
   return Update(
      title=UPDATE_TITLE,
      description=UPDATE_DESCRIPTION,
      update_type=UPDATE_TYPE,
      start_date=START_DATE,
      end_date=END_DATE )


@pytest.fixture
def stub_update_coordinator( monkeypatch: pytest.MonkeyPatch ) -> StubUpdateCoordinator:
   StubUpdateCoordinator.instances = []
   StubUpdateCoordinator.default_success = True
   stub = StubUpdateCoordinator(
      updates=[ _sample_update() ],
      active_updates=[ _sample_update() ] )

   monkeypatch.setattr( connection.DatabaseConnectionProvider, 'open', lambda db_path='animals.db': None )

   def stub_set_connection( conn: Types.Connection | None ) -> None:
      return None

   def stub_clear_connection() -> None:
      if StubUpdateCoordinator.instances:
         StubUpdateCoordinator.instances[ Position.LAST ].closed = True

   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'set', stub_set_connection )
   monkeypatch.setattr( request_connection.RequestConnectionProvider, 'clear', stub_clear_connection )
   patch_coordinator_with_stub( monkeypatch, UpdateCoordinator, stub )

   return stub


def Test_GetUpdates_TestHttpRequest_ExpectMapsVisitDateAndReturnsUpdates(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   update = _sample_update()
   handler = make_handler(
      '/get-updates',
      {
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   expected = update.to_dict()
   expected[ 'has_image' ] = False

   assert result[ 'updates' ] == [ expected ]


def Test_GetUpdates_TestUpdateImageFileExists_ExpectHasImageTrue(
      stub_update_coordinator: StubUpdateCoordinator,
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   ( tmp_path / AssetKeyNormalizer.file_name( UPDATE_TITLE ) ).write_bytes( b'' )
   monkeypatch.setattr( UpdateImageLookup, 'FOLDER', tmp_path )

   handler = make_handler(
      '/get-updates',
      {
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )
   expected = _sample_update().to_dict()
   expected[ 'has_image' ] = True

   assert result[ 'updates' ] == [ expected ]


def Test_GetActiveUpdateOptions_TestDirectCall_ExpectWritesUnexpiredUpdates(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   handler = JsonHandlerTestDouble()

   UpdateController.get_active_update_options( handler )

   expected = _sample_update().to_dict()
   expected[ 'has_image' ] = False

   assert handler.statuses == [ 200 ]
   assert handler.json_response() == {
      'updates': [ expected ],
   }


def Test_CreateUpdate_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   handler = make_handler(
      '/create-update',
      {
         'title': UPDATE_TITLE,
         'description': UPDATE_DESCRIPTION,
         'type': UPDATE_TYPE,
         'startDate': START_DATE,
         'endDate': END_DATE,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_update_coordinator.calls == [
      (
         'create_update',
         {
            'title': UPDATE_TITLE,
            'description': UPDATE_DESCRIPTION,
            'update_type': UPDATE_TYPE,
            'start_date': START_DATE,
            'end_date': END_DATE,
         }
      )
   ]
   assert result[ 'success' ] is True
   assert result[ 'type' ] == UPDATE_TYPE


def Test_CreateUpdate_TestHttpRequest_ExpectOpenEndedDatesRetained(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   handler = make_handler(
      '/create-update',
      {
         'title': 'Open-ended update',
         'description': UPDATE_DESCRIPTION,
         'type': 'Closure',
         'startDate': START_DATE,
         'endDate': None,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'success' ] is True
   assert result[ 'endDate' ] is None


def Test_CreateUpdate_TestHttpRequest_ExpectCouldNotCreateUpdateApiError(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   StubUpdateCoordinator.default_success = False
   handler = make_handler( '/create-update', { 'title': UPDATE_TITLE } )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_CREATE_UPDATE.value


def Test_EndUpdate_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   handler = make_handler(
      '/end-update',
      {
         'title': UPDATE_TITLE,
         'startDate': START_DATE,
         'endDate': DATE_2026_06_15,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_update_coordinator.calls == [
      (
         'end_update',
         {
            'title': UPDATE_TITLE,
            'start_date': START_DATE,
            'end_date': DATE_2026_06_15,
         }
      )
   ]
   assert result[ 'success' ] is True


def Test_EndUpdate_TestHttpRequest_ExpectCouldNotEndUpdateApiError(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   StubUpdateCoordinator.default_success = False
   handler = make_handler( '/end-update', { 'title': UPDATE_TITLE } )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_END_UPDATE.value


def Test_EditUpdate_TestHttpRequest_ExpectMapsPayloadAndSuccessResponse(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   handler = make_handler(
      '/edit-update',
      {
         'title': UPDATE_TITLE,
         'startDate': START_DATE,
         'description': UPDATED_CALF_DETAILS,
         'type': 'Closure',
         'endDate': DATE_2026_07_15,
      }
   )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert stub_update_coordinator.calls == [
      (
         'edit_update',
         {
            'title': UPDATE_TITLE,
            'start_date': START_DATE,
            'description': UPDATED_CALF_DETAILS,
            'update_type': 'Closure',
            'end_date': DATE_2026_07_15,
         }
      )
   ]
   assert result[ 'success' ] is True
   assert result[ 'type' ] == 'Closure'


def Test_EditUpdate_TestHttpRequest_ExpectCouldNotEditUpdateApiError(
      stub_update_coordinator: StubUpdateCoordinator ) -> None:
   StubUpdateCoordinator.default_success = False
   handler = make_handler( '/edit-update', { 'title': UPDATE_TITLE } )

   server.HttpRequestHandler.do_POST( handler )

   result = response_json( handler )

   assert result[ 'apiErrorType' ] == ApiErrorType.COULD_NOT_EDIT_UPDATE.value
