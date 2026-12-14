from __future__ import annotations

from datetime import date
from datetime import time

import pytest

from api.models.zoo_hours import ZooHours
from api.shared.calendar_dates import CalendarDates
from api.shared.date_values import DateValues
from api.zoo_hours.coordinators.zoo_hours_coordinator import ZooHoursCoordinator
from api.zoo_hours.data_access.zoo_hours_provider import ZooHoursProvider
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord
from api.zoo_hours.domain.zoo_hours_builder import ZooHoursBuilder

VISIT_DAY = 15
VISIT_MONTH = 'June'
VISIT_YEAR = 2026
VISIT_DATE = date( 2026, 6, 15 )
DATE_KEY = DateValues.date_key_string( date( 2026, 6, 15 ) )
EARLY_ADMISSION = DateValues.display_time_string( time( 9, 0 ) )
OPEN_TIME = DateValues.display_time_string( time( 9, 30 ) )
LAST_ADMISSION = DateValues.display_time_string( time( 18, 0 ) )
CLOSE_TIME = DateValues.display_time_string( time( 18, 30 ) )

ZOO_HOURS = ZooHours(
   date=DATE_KEY,
   early_admission_time=EARLY_ADMISSION,
   open_time=OPEN_TIME,
   last_admission_time=LAST_ADMISSION,
   close_time=CLOSE_TIME )

def Test_GetZooHours_TestPresentRecord_ExpectBuilt(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoo_hours_record = object()

   monkeypatch.setattr(
      CalendarDates,
      'visit_target_date',
      lambda *_args, **_kwargs: VISIT_DATE )
   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_record',
      lambda _conn, operating_date: zoo_hours_record if operating_date == VISIT_DATE else None )
   monkeypatch.setattr(
      ZooHoursBuilder,
      'build',
      lambda record: ZOO_HOURS if record is zoo_hours_record else None )

   zoo_hours = ZooHoursCoordinator.get_zoo_hours(
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR )

   assert zoo_hours is ZOO_HOURS


def Test_GetZooHours_TestMissingRecord_ExpectNone(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      CalendarDates,
      'visit_target_date',
      lambda *_args, **_kwargs: VISIT_DATE )
   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_record',
      lambda _conn, operating_date: None )

   zoo_hours = ZooHoursCoordinator.get_zoo_hours(
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR )

   assert zoo_hours is None


def Test_GetZooHoursOnOrAfter_TestRecords_ExpectBuiltHours(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   record = object()

   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_records_between',
      lambda _conn, start_date, end_date=None: [ record ] if start_date == DATE_KEY and end_date is None else [] )
   monkeypatch.setattr(
      ZooHoursBuilder,
      'build',
      lambda item: ZOO_HOURS if item is record else None )

   hours = ZooHoursCoordinator.get_zoo_hours_on_or_after( VISIT_DATE )

   assert hours == [ ZOO_HOURS ]


def Test_SetZooHours_TestRecord_ExpectSaved(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved: list[ ZooHoursRecord ] = []

   monkeypatch.setattr(
      ZooHoursProvider,
      'save_zoo_hours',
      lambda _conn, record: saved.append( record ) or True )

   result = ZooHoursCoordinator.set_zoo_hours( ZOO_HOURS )

   assert result is True
   assert saved == [ ZooHoursRecord(
      operating_date=DATE_KEY,
      early_admission_time=EARLY_ADMISSION,
      open_time=OPEN_TIME,
      last_admission_time=LAST_ADMISSION,
      close_time=CLOSE_TIME,
   ) ]


def Test_DeleteZooHours_TestDate_ExpectDeleted(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   deleted: list[ str ] = []

   monkeypatch.setattr(
      ZooHoursProvider,
      'delete_zoo_hours',
      lambda _conn, operating_date: deleted.append( operating_date ) or True )

   result = ZooHoursCoordinator.delete_zoo_hours( DATE_KEY )

   assert result is True
   assert deleted == [ DATE_KEY ]
