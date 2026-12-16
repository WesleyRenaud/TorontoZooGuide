from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.attractions.scheduling.attraction_hours_schedule_adjustment import AttractionHoursScheduleAdjustment
from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.scheduling.core.available_schedule_slot_finder import AvailableScheduleSlotFinder
from api.itinerary.scheduling.items.attraction_itinerary_item_scheduler import AttractionItineraryItemScheduler
from api.itinerary.scheduling.items.itinerary_save_result_builder import ItinerarySaveResultBuilder
from api.itinerary.scheduling.items.parsed_schedule_time_options import ParsedScheduleTimeOptions
from api.itinerary.scheduling.items.prepared_schedule_window import PreparedScheduleWindow
from api.models import Animal
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.operating_hours import OperatingHours

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_08_PM = DateValues.display_time_string( time( 12, 8 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_4_00_PM = DateValues.display_time_string( time( 16, 0 ) )
TIME_4_15_PM = DateValues.display_time_string( time( 16, 15 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

class CommittedTime( NamedTuple ):
   start_time: str
   end_time: str


SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
VISIT_DATE = date( 2026, 6, 20 )
WEEKEND_HOURS = OperatingHours.from_schedule_times( TIME_12_00_PM, TIME_5_00_PM )
assert WEEKEND_HOURS is not None

SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_20,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
   attraction_rows=[
      ItineraryAttractionRecord(
         attraction=SPLASH_ISLAND,
         old_likelihood=None,
         new_likelihood=100,
      ),
   ],
)

SCHEDULE_ITEM_KEY = AttractionScheduleItemKey( name=SPLASH_ISLAND )

ITINERARY_CONTEXT: dict[ str, object ] = {}


@pytest.fixture
def scheduler_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


@pytest.fixture
def stub_save_result( monkeypatch: pytest.MonkeyPatch ) -> None:
   def save_result(
         conn: sqlite3.Connection,
         status: ItineraryErrorType,
         *,
         reasons: list[ ItineraryResultReason ] | None = None,
         **context: object ) -> ItinerarySaveResult:
      return ItinerarySaveResult(
         status=status,
         reasons=reasons or [],
         itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr( ItinerarySaveResultBuilder, 'save_result', save_result )


def Test_AttractionHoursAdjustmentForRequestedTime_TestBeforeOpen_ExpectBeforeOpen() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      TIME_10_00_AM,
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result == AttractionHoursScheduleAdjustment.BEFORE_OPEN


def Test_AttractionHoursAdjustmentForRequestedTime_TestAfterClose_ExpectAfterClose() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      DateValues.display_time_string( time( 17, 30 ) ),
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result == AttractionHoursScheduleAdjustment.AFTER_CLOSE


def Test_AttractionHoursAdjustmentForRequestedTime_TestOverrunClose_ExpectAfterClose() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      DateValues.display_time_string( time( 16, 30 ) ),
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result == AttractionHoursScheduleAdjustment.AFTER_CLOSE


def Test_AttractionHoursAdjustmentForRequestedTime_TestWithinHours_ExpectNone() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      TIME_1_00_PM,
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result is None


def Test_ResolveAdjustedAttractionSlot_TestAfterClose_ExpectSlotEndingAtClose(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )

   slot, error = AttractionItineraryItemScheduler._resolve_adjusted_attraction_slot(
      scheduler_conn,
      SAVED_ITINERARY,
      (
         WEEKEND_HOURS.open_seconds,
         WEEKEND_HOURS.close_seconds,
      ),
      60 * 60,
      hours_adjustment=AttractionHoursScheduleAdjustment.AFTER_CLOSE,
      itinerary_context=ITINERARY_CONTEXT )

   assert error is None
   assert slot == ( TIME_4_00_PM, TIME_5_00_PM )


def Test_Schedule_TestBeforeOpenWithoutConfirmation_ExpectOutsideHours(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( WEEKEND_HOURS.open_seconds, WEEKEND_HOURS.close_seconds ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=WEEKEND_HOURS )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction_name, *, visit_date, zoo_operating_hours: WEEKEND_HOURS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: 60 * 60 )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=TIME_10_00_AM, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.ATTRACTION_OUTSIDE_OPERATING_HOURS


def Test_Schedule_TestCollapsedAttractionWindow_ExpectNoAvailableSlot(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( DateValues.time_value_in_seconds( DateValues.display_time_string( time( 16, 20 ) ) ), DateValues.time_value_in_seconds( DateValues.display_time_string( time( 16, 25 ) ) ) ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_4_00_PM, TIME_4_15_PM ) )

   assert prepared_window.zoo_operating_hours is not None

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction_name, *, visit_date, zoo_operating_hours: (
         OperatingHours.from_schedule_times( TIME_4_00_PM, TIME_4_15_PM )
      ) )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.NO_AVAILABLE_SLOT


def Test_Schedule_TestDefaultTimeAtAttractionOpen_ExpectOpenStart(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoo_hours = OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM )
   assert zoo_hours is not None
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( zoo_hours.open_seconds, zoo_hours.close_seconds ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=zoo_hours )
   committed_times: list[ CommittedTime ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction_name, *, visit_date, zoo_operating_hours: WEEKEND_HOURS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: 60 * 60 )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.schedule_slot_time_resolver.ScheduleWindowPreparer.prepare_zoo_hours',
      lambda conn, saved_itinerary, **context: prepared_window )

   def commit(
         conn: sqlite3.Connection,
         *,
         schedule_item_key: AttractionScheduleItemKey,
         start_time: str,
         end_time: str,
         insert_if_missing: bool,
         itinerary_context: dict[ str, object ] ) -> ItinerarySaveResult:
      committed_times.append( CommittedTime( start_time, end_time ) )
      return ItinerarySaveResult(
         status=ItineraryErrorType.SUCCESS,
         reasons=[],
         itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.commit',
      commit )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.SUCCESS
   assert committed_times == [ CommittedTime( TIME_12_00_PM, TIME_1_00_PM ) ]


def Test_Schedule_TestDefaultTimeAfterPriorAnimal_ExpectAttractionOpenStart(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoo_hours = OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM )
   assert zoo_hours is not None
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM,
         ),
      ],
      attraction_rows=SAVED_ITINERARY.attraction_rows,
   )
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=saved_itinerary,
      window=( zoo_hours.open_seconds, zoo_hours.close_seconds ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=zoo_hours )
   committed_times: list[ CommittedTime ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction_name, *, visit_date, zoo_operating_hours: WEEKEND_HOURS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: 60 * 60 )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel',
      lambda *args, **kwargs: DateValues.time_value_in_seconds( TIME_10_08_AM ) )
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.build(
         date=DATE_2026_06_20,
         selected_exhibits=[],
         animals=[
            Animal(
               species=AFRICAN_LION,
               exhibit=AFRICA_SAVANNA,
               start_time=TIME_10_00_AM,
               end_time=TIME_10_08_AM ),
         ],
         attractions=[],
         transportations=[],
         transportation_stations=[],
         guardians_talks=[],
         wild_encounters=[],
         events=[],
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.schedule_slot_time_resolver.ScheduleWindowPreparer.prepare_zoo_hours',
      lambda conn, saved_itinerary, **context: prepared_window )

   def commit(
         conn: sqlite3.Connection,
         *,
         schedule_item_key: AttractionScheduleItemKey,
         start_time: str,
         end_time: str,
         insert_if_missing: bool,
         itinerary_context: dict[ str, object ] ) -> ItinerarySaveResult:
      committed_times.append( CommittedTime( start_time, end_time ) )
      return ItinerarySaveResult(
         status=ItineraryErrorType.SUCCESS,
         reasons=[],
         itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.commit',
      commit )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.SUCCESS
   assert committed_times == [ CommittedTime( TIME_12_00_PM, TIME_1_00_PM ) ]


def Test_Schedule_TestShortVisitWindow_ExpectSlotAfterPriorAnimal(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   short_visit_window = ( DateValues.time_value_in_seconds( TIME_12_00_PM ), DateValues.time_value_in_seconds( TIME_12_30_PM ) )
   day_hours_window = ( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) )
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_12_00_PM,
      departure_time=TIME_12_30_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_08_PM,
         ),
      ],
      attraction_rows=SAVED_ITINERARY.attraction_rows,
   )
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=saved_itinerary,
      window=short_visit_window,
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM ) )
   committed_times: list[ CommittedTime ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction_name, *, visit_date, zoo_operating_hours: WEEKEND_HOURS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: 60 * 60 )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel',
      lambda *args, **kwargs: DateValues.time_value_in_seconds( TIME_12_00_PM ) )
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.build(
         date=DATE_2026_06_20,
         selected_exhibits=[],
         animals=[
            Animal(
               species=AFRICAN_LION,
               exhibit=AFRICA_SAVANNA,
               start_time=TIME_12_00_PM,
               end_time=TIME_12_08_PM ),
         ],
         attractions=[],
         transportations=[],
         transportation_stations=[],
         guardians_talks=[],
         wild_encounters=[],
         events=[],
         arrival_time=TIME_12_00_PM,
         departure_time=TIME_12_30_PM ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.schedule_slot_time_resolver.ScheduleWindowPreparer.prepare_zoo_hours',
      lambda conn, saved_itinerary, **context: type(
         'Prepared',
         (),
         { 'window': day_hours_window },
      )() )

   def commit(
         conn: sqlite3.Connection,
         *,
         schedule_item_key: AttractionScheduleItemKey,
         start_time: str,
         end_time: str,
         insert_if_missing: bool,
         itinerary_context: dict[ str, object ] ) -> ItinerarySaveResult:
      committed_times.append( CommittedTime( start_time, end_time ) )
      return ItinerarySaveResult(
         status=ItineraryErrorType.SUCCESS,
         reasons=[],
         itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.commit',
      commit )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.SUCCESS
   assert committed_times == [ CommittedTime( TIME_12_30_PM, DateValues.display_time_string( time( 13, 30 ) ) ) ]


def Test_Schedule_TestPrepareWindowFailed_ExpectPropagatedResult(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: ItinerarySaveResult(
         status=ItineraryErrorType.ITINERARY_DATE_NOT_SET,
         reasons=[],
         itinerary=ItineraryBuilder.empty() ) )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.ITINERARY_DATE_NOT_SET


def Test_Schedule_TestMembershipError_ExpectPropagated(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM ) )
   membership_error = ItinerarySaveResult(
      status=ItineraryErrorType.ITEM_NOT_ON_ITINERARY,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], membership_error ) )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.ITEM_NOT_ON_ITINERARY


def Test_Schedule_TestAlreadyScheduled_ExpectItemAlreadyScheduled(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=SPLASH_ISLAND,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_12_00_PM,
            end_time=TIME_1_00_PM,
         ),
      ],
   )
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=saved_itinerary,
      window=( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM ) )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.ITEM_ALREADY_SCHEDULED


def Test_Schedule_TestMissingDuration_ExpectSaveFailed(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM ) )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: None )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=None, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=False )

   assert result.status == ItineraryErrorType.SAVE_FAILED


def Test_AttractionHoursAdjustmentForRequestedTime_TestUnparseableStart_ExpectNone() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      '',
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result is None


def Test_AttractionHoursAdjustmentForRequestedTime_TestMissingStart_ExpectNone() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      None,
      duration_seconds=60 * 60,
      attraction_hours=WEEKEND_HOURS )

   assert result is None


def Test_AttractionHoursAdjustmentForRequestedTime_TestMissingHours_ExpectNone() -> None:
   result = AttractionItineraryItemScheduler._attraction_hours_adjustment_for_requested_time(
      TIME_1_00_PM,
      duration_seconds=60 * 60,
      attraction_hours=None )

   assert result is None


def Test_ResolveAdjustedAttractionSlot_TestBeforeOpen_ExpectResolverSlot(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleSlotTimeResolver.resolve',
      lambda *args, **kwargs: ( ( TIME_12_00_PM, TIME_1_00_PM ), None ) )

   slot, error = AttractionItineraryItemScheduler._resolve_adjusted_attraction_slot(
      scheduler_conn,
      SAVED_ITINERARY,
      ( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      60 * 60,
      hours_adjustment=AttractionHoursScheduleAdjustment.BEFORE_OPEN,
      itinerary_context=ITINERARY_CONTEXT )

   assert slot == ( TIME_12_00_PM, TIME_1_00_PM )
   assert error is None


def Test_ResolveAdjustedAttractionSlot_TestAfterCloseNoSlot_ExpectNoAvailableSlot(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      AvailableScheduleSlotFinder,
      'find_previous',
      lambda *args, **kwargs: None )

   slot, error = AttractionItineraryItemScheduler._resolve_adjusted_attraction_slot(
      scheduler_conn,
      SAVED_ITINERARY,
      ( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      60 * 60,
      hours_adjustment=AttractionHoursScheduleAdjustment.AFTER_CLOSE,
      itinerary_context=ITINERARY_CONTEXT )

   assert slot is None
   assert error is not None
   assert error.status == ItineraryErrorType.NO_AVAILABLE_SLOT


def Test_Schedule_TestConfirmedOutsideHoursSlotError_ExpectSuppressedSlotError(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SAVED_ITINERARY,
      window=( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      visit_date=VISIT_DATE,
      zoo_operating_hours=OperatingHours.from_schedule_times( TIME_9_30_AM, TIME_5_00_PM ) )
   slot_error = ItinerarySaveResult(
      status=ItineraryErrorType.NO_AVAILABLE_SLOT,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ScheduleWindowPreparer.prepare',
      lambda conn, saved_itinerary, **context: prepared_window )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda *args, **kwargs: WEEKEND_HOURS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.ListedScheduleItemPersister.prepare',
      lambda *args, **kwargs: ( [], None ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.attraction_itinerary_item_scheduler.AttractionOrTransportationDurationResolver.default_seconds',
      lambda conn, attraction_name: 60 * 60 )
   monkeypatch.setattr(
      AttractionItineraryItemScheduler,
      '_resolve_adjusted_attraction_slot',
      lambda *args, **kwargs: ( None, slot_error ) )

   result = AttractionItineraryItemScheduler.schedule(
      scheduler_conn,
      SCHEDULE_ITEM_KEY,
      ParsedScheduleTimeOptions( start_time=TIME_10_00_AM, duration_minutes=None ),
      itinerary_context=ITINERARY_CONTEXT,
      confirming_schedule_item_not_on_itinerary=False,
      confirming_attraction_outside_operating_hours=True )

   assert result.status == ItineraryErrorType.NO_AVAILABLE_SLOT
