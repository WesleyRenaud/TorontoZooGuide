from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.patch_coordinator import patch_coordinator_with_stub
from api_test_support.post_handler import make_handler
from api_test_support.post_handler import response_json
from api_test_support.stub_zoo_hours_coordinator import StubZooHoursCoordinator
import pytest

import api.http_request_handler as server
from api.models.zoo_hours import ZooHours
from api.shared.date_values import DateValues
from api.zoo_hours.coordinators.zoo_hours_coordinator import ZooHoursCoordinator


VISIT_MONTH = 'June'
VISIT_DAY = 20
VISIT_YEAR = 2026


def _sample_zoo_hours() -> ZooHours:
   return ZooHours(
      date=DateValues.date_key_string( date( 2026, 6, 20 ) ),
      early_admission_time=DateValues.time_key_string( time( 9, 0 ) ),
      open_time=DateValues.time_key_string( time( 9, 30 ) ),
      last_admission_time=DateValues.time_key_string( time( 18, 0 ) ),
      close_time=DateValues.time_key_string( time( 19, 0 ) ) )


@pytest.fixture
def stub_zoo_hours_coordinator(
      monkeypatch: pytest.MonkeyPatch,
      stub_database_connection: None ) -> StubZooHoursCoordinator:
   StubZooHoursCoordinator.instances = []
   stub = StubZooHoursCoordinator( zoo_hours=_sample_zoo_hours() )
   patch_coordinator_with_stub( monkeypatch, ZooHoursCoordinator, stub )
   return stub


def Test_GetZooHours_TestHttpRequest_ExpectMapsVisitDateAndReturnsHours(
      stub_zoo_hours_coordinator: StubZooHoursCoordinator ) -> None:
   zoo_hours = _sample_zoo_hours()
   handler = make_handler(
      '/get-zoo-hours',
      {
         'day': VISIT_DAY,
         'month': VISIT_MONTH,
         'year': VISIT_YEAR,
      }
   )

   server.HttpRequestHandler.do_POST( handler )
   result = response_json( handler )

   assert handler.statuses == [ 200 ]
   assert stub_zoo_hours_coordinator.calls == [
      (
         'get_zoo_hours',
         {
            'day': VISIT_DAY,
            'month': VISIT_MONTH,
            'year': VISIT_YEAR,
         }
      )
   ]
   assert result[ 'hours' ] == zoo_hours.to_dict()


def Test_GetZooHours_TestHttpRequest_ExpectNullWhenCoordinatorReturnsNone(
      stub_zoo_hours_coordinator: StubZooHoursCoordinator ) -> None:
   stub_zoo_hours_coordinator.zoo_hours = None
   handler = make_handler( '/get-zoo-hours', {} )

   server.HttpRequestHandler.do_POST( handler )
   result = response_json( handler )

   assert result[ 'hours' ] is None
