from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from api_test_support.test_places import TestPlaces
import pytest

from api.exhibits.coordinators.exhibit_coordinator import ExhibitCoordinator
from api.exhibits.data_access.closed_exhibit_name_provider import ClosedExhibitNameProvider
from api.exhibits.data_access.exhibit_closure_record import ExhibitClosureRecord
from api.exhibits.data_access.exhibit_provider import ExhibitProvider
from api.exhibits.data_access.exhibit_status_provider import ExhibitStatusProvider
from api.exhibits.domain.region_options_builder import RegionOptionsBuilder
from api.exhibits.domain.regions_with_exhibits_builder import RegionsWithExhibitsBuilder
from api.exhibits.domain.seasonal_exhibit import SeasonalExhibit
from api.exhibits.domain.seasonal_exhibit_builder import SeasonalExhibitBuilder
from api.exhibits.status.exhibit_closed_status import ExhibitClosedStatus
from api.exhibits.status.exhibit_status_builder import ExhibitStatusBuilder
from api.models.date_range import DateRange
from api.models.region import Region
from api.models.region_with_exhibits import RegionWithExhibits
from api.shared.calendar_dates import CalendarDates
from api.shared.calendar_dates import DateValues
from api.types import Types

DATE_2026_09_16 = DateValues.date_key_string( date( 2026, 9, 16 ) )

VISIT_DAY = 15
VISIT_MONTH = 'June'
VISIT_YEAR = 2026
VISIT_DATE = date( 2026, 6, 15 )
REGION_NAME = 'Africa'
EXHIBIT_NAME = TestPlaces.exhibits.AFRICA_SAVANNA
ANIMAL_NAME = TestPlaces.animals.AFRICAN_LION
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Closed for habitat work.'

REGION = Region( name=REGION_NAME, has_exhibits=True )
REGION_WITH_EXHIBITS = RegionWithExhibits(
   name=REGION_NAME,
   exhibits=[ EXHIBIT_NAME ] )
CLOSED_STATUS = ExhibitClosedStatus(
   exhibit=EXHIBIT_NAME,
   start_date=START_DATE,
   end_date=END_DATE,
   message=MESSAGE,
   is_closed_for_season=True )
DATE_RANGE = DateRange(
   start_date=START_DATE,
   end_date=END_DATE )


@dataclass
class StubClosureRecord():
   pass


def Test_GetExhibitsInRegion_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ExhibitProvider,
      'fetch_exhibit_names_in_region',
      lambda _conn, *, region: [ EXHIBIT_NAME ] if region == REGION_NAME else [] )

   exhibits_in_region = ExhibitCoordinator.get_exhibits_in_region( REGION_NAME )

   assert exhibits_in_region == [ EXHIBIT_NAME ]


def Test_GetExhibits_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ExhibitProvider,
      'fetch_exhibit_names',
      lambda _conn: [ EXHIBIT_NAME ] )

   exhibits = ExhibitCoordinator.get_exhibits()

   assert exhibits == [ EXHIBIT_NAME ]


def Test_GetRegions_TestProviderAndBuilder_ExpectRegions(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   region_rows = [ object() ]

   monkeypatch.setattr(
      ExhibitProvider,
      'fetch_region_exhibit_rows',
      lambda _conn: region_rows )
   monkeypatch.setattr(
      RegionOptionsBuilder,
      'build',
      lambda rows: [ REGION ] if rows is region_rows else [] )

   regions = ExhibitCoordinator.get_regions()

   assert regions == [ REGION ]


def Test_GetRegionsWithExhibits_TestProviderAndBuilder_ExpectRegions(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   region_rows = [ object() ]

   monkeypatch.setattr(
      ExhibitProvider,
      'fetch_region_exhibit_rows',
      lambda _conn: region_rows )
   monkeypatch.setattr(
      RegionsWithExhibitsBuilder,
      'build',
      lambda rows: [ REGION_WITH_EXHIBITS ] if rows is region_rows else [] )

   regions_with_exhibits = ExhibitCoordinator.get_regions_with_exhibits()

   assert regions_with_exhibits == [ REGION_WITH_EXHIBITS ]


def Test_GetNamesOfAnimalsInExhibit_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ExhibitProvider,
      'fetch_animal_names_in_exhibit',
      lambda _conn, *, exhibit: [ ANIMAL_NAME ] if exhibit == EXHIBIT_NAME else [] )

   names_of_animals_in_exhibit = ExhibitCoordinator.get_names_of_animals_in_exhibit( EXHIBIT_NAME )

   assert names_of_animals_in_exhibit == [ ANIMAL_NAME ]


def Test_GetClosureRecords_TestProvider_ExpectRecords(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   closure_record = ExhibitClosureRecord(
      exhibit=EXHIBIT_NAME,
      closed_start=START_DATE,
      closed_end=END_DATE,
      closed_message='',
      is_closed_for_season=True )

   monkeypatch.setattr(
      ExhibitStatusProvider,
      'fetch_closure_records',
      lambda _conn: [ closure_record ] )

   records = ExhibitCoordinator.get_closure_records()

   assert records == [ closure_record ]


def Test_GetSeasonalExhibits_TestClosures_ExpectBuiltExhibits(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   exhibits = [ EXHIBIT_NAME ]
   closure_records = [ ExhibitClosureRecord(
      exhibit=EXHIBIT_NAME,
      closed_start=START_DATE,
      closed_end=None,
      closed_message='',
      is_closed_for_season=True,
   ) ]
   built = [ SeasonalExhibit(
      name=EXHIBIT_NAME,
      is_closed=True,
      start=date( 2026, 6, 1 ),
      end=None,
      closed_for_season=True,
   ) ]
   captured: dict[ str, object ] = {}

   monkeypatch.setattr( ExhibitCoordinator, 'get_exhibits', lambda: exhibits )
   monkeypatch.setattr( ExhibitCoordinator, 'get_closure_records', lambda: closure_records )

   def build( **kwargs: object ) -> list[ SeasonalExhibit ]:
      captured.update( kwargs )
      return built

   monkeypatch.setattr( SeasonalExhibitBuilder, 'build', build )

   result = ExhibitCoordinator.get_seasonal_exhibits()

   assert result is built
   assert captured[ 'exhibits' ] is exhibits
   assert captured[ 'closure_records' ] is closure_records


def Test_GetClosedExhibitsForVisitDate_TestProviderAndBuilder_ExpectNames(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   closure_records = [ StubClosureRecord() ]
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      CalendarDates,
      'visit_target_date',
      lambda **_kwargs: VISIT_DATE )
   monkeypatch.setattr(
      ExhibitStatusProvider,
      'fetch_closure_records',
      lambda _conn: closure_records )

   def exhibit_names_closed_on_visit_date(
         records: list[ StubClosureRecord ],
         target_date: date ) -> list[ str ]:
      captured[ 'records' ] = records
      captured[ 'target_date' ] = target_date
      return [ EXHIBIT_NAME ]

   monkeypatch.setattr(
      ExhibitStatusBuilder,
      'exhibit_names_closed_on_visit_date',
      exhibit_names_closed_on_visit_date )

   closed_exhibits_for_visit_date = ExhibitCoordinator.get_closed_exhibits_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert closed_exhibits_for_visit_date == [ EXHIBIT_NAME ]
   assert captured[ 'records' ] is closure_records
   assert captured[ 'target_date' ] == VISIT_DATE


def Test_GetClosedExhibitOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_closed_exhibit_names(
         _conn: Types.Connection,
         today: str,
         for_season_only: bool ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'for_season_only' ] = for_season_only
      return [ EXHIBIT_NAME ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      ClosedExhibitNameProvider,
      'fetch_closed_exhibit_names',
      fetch_closed_exhibit_names )

   closed_exhibit_options = ExhibitCoordinator.get_closed_exhibit_options( for_season_only=True )

   assert closed_exhibit_options == [ EXHIBIT_NAME ]
   assert captured == { 'today': DATE_2026_09_16, 'for_season_only': True }


def Test_SetExhibitAsClosed_TestBuilderAndProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def build_closed_status( **kwargs: object ) -> ExhibitClosedStatus:
      captured[ 'builder_kwargs' ] = kwargs
      return CLOSED_STATUS

   monkeypatch.setattr( ExhibitStatusBuilder, 'build_closed_status', build_closed_status )

   def save_closed_status(
         _conn: Types.Connection,
         *,
         exhibit: str,
         start_date: Types.DateInput,
         end_date: Types.DateInput,
         message: str,
         is_closed_for_season: bool ) -> bool:
      captured[ 'args' ] = ( exhibit, start_date, end_date, message, is_closed_for_season )
      return True

   monkeypatch.setattr( ExhibitStatusProvider, 'save_closed_status', save_closed_status )

   result = ExhibitCoordinator.set_exhibit_as_closed(
      EXHIBIT_NAME,
      START_DATE,
      END_DATE,
      MESSAGE,
      is_closed_for_season=True )

   assert result is True
   assert captured[ 'builder_kwargs' ] == {
      'exhibit': EXHIBIT_NAME,
      'start_date': START_DATE,
      'end_date': END_DATE,
      'message': MESSAGE,
      'is_closed_for_season': True,
   }
   assert captured[ 'args' ] == ( EXHIBIT_NAME, START_DATE, END_DATE, MESSAGE, True )


def Test_SetExhibitAsOpen_TestProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      DateValues,
      'resolve_open_ended_date_range',
      lambda **_kwargs: DATE_RANGE )

   def save_open_status(
         _conn: Types.Connection,
         *,
         exhibit: str,
         start_date: Types.DateInput,
         end_date: Types.DateInput ) -> bool:
      captured[ 'args' ] = ( exhibit, start_date, end_date )
      return True

   monkeypatch.setattr( ExhibitStatusProvider, 'save_open_status', save_open_status )

   result = ExhibitCoordinator.set_exhibit_as_open(
      EXHIBIT_NAME,
      START_DATE,
      END_DATE )

   assert result is True
   assert captured[ 'args' ] == ( EXHIBIT_NAME, START_DATE, END_DATE )
