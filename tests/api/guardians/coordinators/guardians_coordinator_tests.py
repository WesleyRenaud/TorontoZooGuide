from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.cancellations.guardians_talk_cancellation_input import GuardiansTalkCancellationInput
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.guardians.data_access.guardians_talk_cancellation_provider import GuardiansTalkCancellationProvider
from api.guardians.data_access.guardians_talk_day_schedule_provider import GuardiansTalkDayScheduleProvider
from api.guardians.data_access.guardians_talk_occurrence_provider import GuardiansTalkOccurrenceProvider
from api.guardians.data_access.guardians_talk_schedule_name_provider import GuardiansTalkScheduleNameProvider
from api.guardians.data_access.guardians_talk_schedule_provider import GuardiansTalkScheduleProvider
from api.guardians.data_access.meet_the_guardians_talk_provider import MeetTheGuardiansTalkProvider
from api.guardians.data_access.meet_the_guardians_talk_record import MeetTheGuardiansTalkRecord
from api.guardians.domain.guardians_talk_builder import GuardiansTalkBuilder
from api.guardians.domain.guardians_talk_linked_animals_builder import GuardiansTalkLinkedAnimalsBuilder
from api.guardians.domain.guardians_talk_option import GuardiansTalkOption
from api.guardians.itinerary.itinerary_guardians_talks_builder import ItineraryGuardiansTalksBuilder
from api.guardians.occurrences.guardians_talk_occurrence_input import GuardiansTalkOccurrenceInput
from api.guardians.scheduling.guardians_talk_day_schedule_builder import GuardiansTalkDayScheduleBuilder
from api.guardians.scheduling.guardians_talk_day_schedule_finder import GuardiansTalkDayScheduleFinder
from api.guardians.scheduling.guardians_talk_occurrences_builder import GuardiansTalkOccurrencesBuilder
from api.guardians.scheduling.guardians_talk_schedule_builder import GuardiansTalkScheduleBuilder
from api.guardians.scheduling.guardians_talk_schedule_conflict_resolver import GuardiansTalkScheduleConflictResolver
from api.guardians.scheduling.guardians_talk_schedule_end_input import GuardiansTalkScheduleEndInput
from api.guardians.scheduling.guardians_talk_schedule_input import GuardiansTalkScheduleInput
from api.guardians.search.guardians_talks_matching_query_builder import GuardiansTalksMatchingQueryBuilder
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.models import GuardiansTalk
from api.models import ScheduledOccurrence
from api.shared.api_operation_failure import ApiOperationFailure
from api.shared.calendar_dates import DateValues
from api.shared.enums.api_error_type import ApiErrorType
from api.types import Types

DATE_2026_09_16 = DateValues.date_key_string( date( 2026, 9, 16 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )

TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )
ADDED_TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )
MESSAGE = 'Talk cancelled today.'
VISIT_MONTH = 'June'
VISIT_DAY = 15
VISIT_YEAR = 2026
TARGET_DATE = date( 2026, 6, 15 )
QUERY = 'lion'
OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )

SCHEDULE_ROW = {
   'time': TALK_TIME,
   'monday': True,
   'tuesday': True,
   'wednesday': True,
   'thursday': True,
   'friday': True,
   'saturday': False,
   'sunday': False,
}

SCHEDULE_INPUT = GuardiansTalkScheduleInput(
   talk_name=TALK_NAME,
   location=TALK_LOCATION,
   start_date=START_DATE,
   end_date=END_DATE,
   talk_time=TALK_TIME,
   monday=True,
   tuesday=True,
   wednesday=True,
   thursday=True,
   friday=True,
   saturday=False,
   sunday=False,
   message=MESSAGE )

GUARDIANS_TALK = GuardiansTalk(
   name=TALK_NAME,
   location=TALK_LOCATION,
   x_coord=1.0,
   y_coord=2.0,
   start_time=TALK_TIME )


def Test_GetGuardiansTalkLocations_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MeetTheGuardiansTalkProvider,
      'fetch_guardians_talk_locations',
      lambda _conn: [ TALK_LOCATION ] )

   guardians_talk_locations = GuardiansCoordinator.get_guardians_talk_locations()

   assert guardians_talk_locations == [ TALK_LOCATION ]


def Test_GetGuardiansTalkNames_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MeetTheGuardiansTalkProvider,
      'fetch_guardians_talk_names',
      lambda _conn: [ TALK_NAME ] )

   guardians_talk_names = GuardiansCoordinator.get_guardians_talk_names()

   assert guardians_talk_names == [ TALK_NAME ]


def Test_GetGuardiansTalkNamesAtLocation_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   talk_option = GuardiansTalkOption( name=TALK_NAME )

   def fetch(
         _conn: Types.Connection,
         *,
         location: str ) -> list[ GuardiansTalkOption ]:
      captured[ 'location' ] = location
      return [ talk_option ]

   monkeypatch.setattr(
      MeetTheGuardiansTalkProvider,
      'fetch_guardians_talk_names_at_location',
      fetch )

   guardians_talk_names_at_location = GuardiansCoordinator.get_guardians_talk_names_at_location(
      TALK_LOCATION )

   assert guardians_talk_names_at_location == [ talk_option ]
   assert captured[ 'location' ] == TALK_LOCATION


def Test_GetGuardiansTalkScheduleOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   talk_option = GuardiansTalkOption( name=TALK_NAME )

   def fetch_scheduled_talk_names(
         _conn: Types.Connection,
         today: str,
         location: str ) -> list[ GuardiansTalkOption ]:
      captured[ 'today' ] = today
      captured[ 'location' ] = location
      return [ talk_option ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      GuardiansTalkScheduleNameProvider,
      'fetch_scheduled_talk_names',
      fetch_scheduled_talk_names )

   guardians_talk_schedule_options = GuardiansCoordinator.get_guardians_talk_schedule_options(
      TALK_LOCATION )

   assert guardians_talk_schedule_options == [ talk_option ]
   assert captured == {
      'today': DATE_2026_09_16,
      'location': TALK_LOCATION,
   }


def Test_GetGuardiansTalkScheduleLocationOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_scheduled_talk_locations(
         _conn: Types.Connection,
         today: str ) -> list[ str ]:
      captured[ 'today' ] = today
      return [ TALK_LOCATION ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      GuardiansTalkScheduleNameProvider,
      'fetch_scheduled_talk_locations',
      fetch_scheduled_talk_locations )

   guardians_talk_schedule_location_options = GuardiansCoordinator.get_guardians_talk_schedule_location_options()

   assert guardians_talk_schedule_location_options == [ TALK_LOCATION ]
   assert captured == { 'today': DATE_2026_09_16 }


def Test_GetGuardiansTalkDetails_TestBuilderResult_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk_records = [ object() ]
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      MeetTheGuardiansTalkProvider,
      'fetch_meet_the_guardians_talk_records',
      lambda _conn: talk_records )

   def build_details(
         records: list[ MeetTheGuardiansTalkRecord ],
         *,
         guardians_talks_to_include: list[ str ] | None = None ) -> list[ GuardiansTalk ]:
      captured[ 'records' ] = records
      captured[ 'include' ] = guardians_talks_to_include
      return [ GUARDIANS_TALK ]

   monkeypatch.setattr( GuardiansTalkBuilder, 'build_details', build_details )

   guardians_talk_details = GuardiansCoordinator.get_guardians_talk_details(
      guardians_talks_to_include=[ TALK_NAME ] )

   assert guardians_talk_details == [ GUARDIANS_TALK ]
   assert captured[ 'records' ] is talk_records
   assert captured[ 'include' ] == [ TALK_NAME ]


def Test_GetGuardiansTalkOccurrences_TestProvidersAndBuilder_ExpectOccurrences(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   schedule_records = [ object() ]
   cancellation_records = [ object() ]
   occurrence_records = [ object() ]
   expected = [ ScheduledOccurrence(
      date=OCCURRENCE_DATE,
      time=TALK_TIME ) ]
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'fetch_schedule_records_for_occurrences',
      lambda *_args, **_kwargs: schedule_records )
   monkeypatch.setattr(
      GuardiansTalkCancellationProvider,
      'fetch_cancellation_records',
      lambda *_args, **_kwargs: cancellation_records )
   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'fetch_occurrence_records',
      lambda *_args, **_kwargs: occurrence_records )

   def build( **kwargs: object ) -> list[ ScheduledOccurrence ]:
      captured.update( kwargs )
      return expected

   monkeypatch.setattr( GuardiansTalkOccurrencesBuilder, 'build', build )

   guardians_talk_occurrences = GuardiansCoordinator.get_guardians_talk_occurrences(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      days_ahead=3,
      enclosure_name=None )

   assert guardians_talk_occurrences == expected
   assert captured[ 'schedule_records' ] is schedule_records
   assert captured[ 'cancellation_records' ] is cancellation_records
   assert captured[ 'occurrence_records' ] is occurrence_records
   assert captured[ 'days_ahead' ] == 3


def Test_SetGuardiansTalkSchedule_TestBuiltSchedules_ExpectSaved(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved: list[ GuardiansTalkScheduleInput ] = []

   monkeypatch.setattr(
      GuardiansTalkScheduleBuilder,
      'build',
      lambda **_kwargs: SCHEDULE_INPUT )

   def save_schedule(
         _conn: Types.Connection,
         schedule: GuardiansTalkScheduleInput ) -> bool:
      saved.append( schedule )
      return True

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'save_schedule',
      save_schedule )

   result = GuardiansCoordinator.set_guardians_talk_schedule(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      schedule_rows=[ SCHEDULE_ROW ],
      enclosure_name=None )

   assert result is True
   assert saved == [ SCHEDULE_INPUT ]


def Test_ReplaceGuardiansTalkScheduleOverlaps_TestResolver_ExpectCalled(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved: list[ GuardiansTalkScheduleInput ] = []

   monkeypatch.setattr(
      GuardiansTalkScheduleBuilder,
      'build',
      lambda **_kwargs: SCHEDULE_INPUT )

   def save_replacing(
         _conn: Types.Connection,
         schedule: GuardiansTalkScheduleInput ) -> bool:
      saved.append( schedule )
      return True

   monkeypatch.setattr(
      GuardiansTalkScheduleConflictResolver,
      'save_replacing_overlaps',
      save_replacing )

   result = GuardiansCoordinator.replace_guardians_talk_schedule_overlaps(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      schedule_rows=[ SCHEDULE_ROW ],
      enclosure_name=None )

   assert result is True
   assert saved == [ SCHEDULE_INPUT ]


def Test_TrimGuardiansTalkScheduleOverlaps_TestResolver_ExpectCalled(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved: list[ GuardiansTalkScheduleInput ] = []

   monkeypatch.setattr(
      GuardiansTalkScheduleBuilder,
      'build',
      lambda **_kwargs: SCHEDULE_INPUT )

   def save_trimming(
         _conn: Types.Connection,
         schedule: GuardiansTalkScheduleInput ) -> bool:
      saved.append( schedule )
      return True

   monkeypatch.setattr(
      GuardiansTalkScheduleConflictResolver,
      'save_trimming_overlaps',
      save_trimming )

   result = GuardiansCoordinator.trim_guardians_talk_schedule_overlaps(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      schedule_rows=[ SCHEDULE_ROW ],
      enclosure_name=None )

   assert result is True
   assert saved == [ SCHEDULE_INPUT ]


def Test_SetGuardiansTalkSchedule_TestEmptyScheduleRows_ExpectFalse(
      stub_request_connection: None ) -> None:
   result = GuardiansCoordinator.set_guardians_talk_schedule(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      schedule_rows=[],
      enclosure_name=None )

   assert result is False


def Test_SetGuardiansTalkSchedule_TestSaveFails_ExpectFalse(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuardiansTalkScheduleBuilder,
      'build',
      lambda **_kwargs: SCHEDULE_INPUT )
   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'save_schedule',
      lambda *_args, **_kwargs: False )

   result = GuardiansCoordinator.set_guardians_talk_schedule(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      schedule_rows=[ SCHEDULE_ROW ],
      enclosure_name=None )

   assert result is False


def Test_EndGuardiansTalkSchedule_TestSaveEnds_ExpectTrue(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved_times: list[ str ] = []

   def save_schedule_end(
         _conn: Types.Connection,
         *,
         schedule_end: GuardiansTalkScheduleEndInput ) -> bool:
      saved_times.append( schedule_end.talk_time )
      return True

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'save_schedule_end',
      save_schedule_end )

   result = GuardiansCoordinator.end_guardians_talk_schedule(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      schedule_end_date=END_DATE,
      talk_times=[ TALK_TIME, ADDED_TALK_TIME ],
      enclosure_name=None )

   assert result is True
   assert saved_times == [ TALK_TIME, ADDED_TALK_TIME ]


def Test_EndGuardiansTalkSchedule_TestSaveFails_ExpectFalse(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'save_schedule_end',
      lambda *_args, **_kwargs: False )

   result = GuardiansCoordinator.end_guardians_talk_schedule(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      schedule_end_date=END_DATE,
      talk_times=[ TALK_TIME ],
      enclosure_name=None )

   assert result is False


def Test_CancelGuardiansTalkOccurrence_TestSaveCancellations_ExpectTrue(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved_times: list[ str ] = []

   def save_cancellation(
         _conn: Types.Connection,
         *,
         cancellation: GuardiansTalkCancellationInput ) -> bool:
      saved_times.append( cancellation.talk_time )
      return True

   monkeypatch.setattr(
      GuardiansTalkCancellationProvider,
      'save_cancellation',
      save_cancellation )

   result = GuardiansCoordinator.cancel_guardians_talk_occurrence(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      talk_times=[ TALK_TIME ],
      enclosure_name=None )

   assert result is True
   assert saved_times == [ TALK_TIME ]


def Test_CancelGuardiansTalkOccurrence_TestSaveFails_ExpectFalse(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuardiansTalkCancellationProvider,
      'save_cancellation',
      lambda *_args, **_kwargs: False )

   result = GuardiansCoordinator.cancel_guardians_talk_occurrence(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      talk_times=[ TALK_TIME ],
      enclosure_name=None )

   assert result is False


def Test_GetGuardiansTalksForSavedItinerary_TestEmpty_ExpectEmpty() -> None:
   guardians_talks_for_saved_itinerary = GuardiansCoordinator.get_guardians_talks_for_saved_itinerary( [] )

   assert guardians_talks_for_saved_itinerary == []


def Test_GetGuardiansTalksForSavedItinerary_TestSavedTalks_ExpectLinkedTalks(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved = [
      ItineraryGuardiansTalkRecord(
         talk_name=TALK_NAME,
         start_time=TALK_TIME,
         end_time=DateValues.display_time_string( time( 10, 30 ) ),
         is_deleted=False ),
   ]
   details = [ GUARDIANS_TALK ]
   itinerary_talks = [
      GuardiansTalk(
         name=TALK_NAME,
         location=TALK_LOCATION,
         x_coord=1.0,
         y_coord=2.0,
         start_time=TALK_TIME ),
   ]
   linked = [
      GuardiansTalk(
         name=TALK_NAME,
         location=TALK_LOCATION,
         x_coord=1.0,
         y_coord=2.0,
         start_time=TALK_TIME,
         linked_animals=[] ),
   ]

   monkeypatch.setattr(
      GuardiansCoordinator,
      'get_guardians_talk_details',
      lambda names: details if names == [ TALK_NAME ] else [] )
   monkeypatch.setattr(
      ItineraryGuardiansTalksBuilder,
      'build',
      lambda talks, saved_talks: itinerary_talks if talks is details else [] )
   monkeypatch.setattr(
      GuardiansTalkLinkedAnimalsBuilder,
      'attach',
      lambda _conn, talks: linked if talks is itinerary_talks else [] )

   guardians_talks_for_saved_itinerary = GuardiansCoordinator.get_guardians_talks_for_saved_itinerary(
      saved )

   assert guardians_talks_for_saved_itinerary == linked


def Test_GetGuardiansTalkScheduleForTargetDate_TestProvidersAndBuilders_ExpectTalks(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   records = [ object() ]
   day_talks = [ GUARDIANS_TALK ]
   linked = [ GUARDIANS_TALK ]

   monkeypatch.setattr(
      GuardiansTalkDayScheduleProvider,
      'fetch_day_schedule_records',
      lambda _conn, target: records if target == TARGET_DATE.isoformat() else [] )
   monkeypatch.setattr(
      GuardiansTalkDayScheduleBuilder,
      'build_from_records',
      lambda fetched: day_talks if fetched is records else [] )
   monkeypatch.setattr(
      GuardiansTalkLinkedAnimalsBuilder,
      'attach',
      lambda _conn, talks: linked if talks is day_talks else [] )

   guardians_talk_schedule_for_target_date = GuardiansCoordinator.get_guardians_talk_schedule_for_target_date(
      TARGET_DATE )

   assert guardians_talk_schedule_for_target_date == linked


def Test_GetGuardiansTalkSchedule_TestVisitDate_ExpectDelegatesToTargetDate(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuardiansCoordinator,
      'get_guardians_talk_schedule_for_target_date',
      lambda target: [ GUARDIANS_TALK ] if target == TARGET_DATE else [] )

   guardians_talk_schedule = GuardiansCoordinator.get_guardians_talk_schedule(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert guardians_talk_schedule == [ GUARDIANS_TALK ]


def Test_GetGuardiansTalksMatchingQuery_TestScheduleAndBuilder_ExpectMatches(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   day_talks = [ GUARDIANS_TALK ]
   matched = [ GUARDIANS_TALK ]

   monkeypatch.setattr(
      GuardiansCoordinator,
      'get_guardians_talk_schedule',
      lambda **_kwargs: day_talks )
   monkeypatch.setattr(
      GuardiansTalksMatchingQueryBuilder,
      'build',
      lambda talks, query: matched if talks is day_talks and query == QUERY else [] )

   guardians_talks_matching_query = GuardiansCoordinator.get_guardians_talks_matching_query(
      query=QUERY,
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert guardians_talks_matching_query == matched


def Test_GetGuardiansTalkOnDaySchedule_TestProvidedDaySchedule_ExpectFinderResult(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   day_schedule = [ GUARDIANS_TALK ]
   captured: dict[ str, object ] = {}

   def find(
         rows: list[ GuardiansTalk ],
         talk_name: str,
         *,
         start_time: str,
         enclosure_name: str | None = None ) -> GuardiansTalk | None:
      captured[ 'rows' ] = rows
      captured[ 'talk_name' ] = talk_name
      captured[ 'start_time' ] = start_time
      return GUARDIANS_TALK

   monkeypatch.setattr(
      GuardiansTalkDayScheduleFinder,
      'find_on_day_schedule',
      find )

   guardians_talk_on_day_schedule = GuardiansCoordinator.get_guardians_talk_on_day_schedule(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      talk_name=TALK_NAME,
      year=VISIT_YEAR,
      start_time=TALK_TIME,
      enclosure_name=None,
      day_schedule=day_schedule )

   assert guardians_talk_on_day_schedule is GUARDIANS_TALK
   assert captured[ 'rows' ] is day_schedule
   assert captured[ 'talk_name' ] == TALK_NAME
   assert captured[ 'start_time' ] == TALK_TIME


def Test_GetGuardiansTalkOnDaySchedule_TestMissingDaySchedule_ExpectFetchesSchedule(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   fetched = [ GUARDIANS_TALK ]

   monkeypatch.setattr(
      GuardiansCoordinator,
      'get_guardians_talk_schedule',
      lambda **_kwargs: fetched )
   monkeypatch.setattr(
      GuardiansTalkDayScheduleFinder,
      'find_on_day_schedule',
      lambda rows, *_args, **_kwargs: GUARDIANS_TALK if rows is fetched else None )

   guardians_talk_on_day_schedule = GuardiansCoordinator.get_guardians_talk_on_day_schedule(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      talk_name=TALK_NAME,
      year=VISIT_YEAR,
      start_time=TALK_TIME,
      enclosure_name=None )

   assert guardians_talk_on_day_schedule is GUARDIANS_TALK


def Test_AddGuardiansTalkOccurrence_TestExistingOccurrence_ExpectAlreadyExistsFailure(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   def occurrence_exists(
         _conn: Types.Connection,
         talk_name: str,
         location: str,
         occurrence_date: Types.DateKey,
         talk_time: str,
         enclosure_name: str | None = None,
   ) -> bool:
      return (
         talk_name == TALK_NAME
         and location == TALK_LOCATION
         and occurrence_date == OCCURRENCE_DATE
         and talk_time == TALK_TIME )

   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'occurrence_exists',
      occurrence_exists )

   success, failure = GuardiansCoordinator.add_guardians_talk_occurrence(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      talk_times=[ TALK_TIME ],
      enclosure_name=None )

   assert success is False
   assert failure == ApiOperationFailure(
      error_type=ApiErrorType.GUARDIANS_TALK_OCCURRENCE_ALREADY_EXISTS,
      params={
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': OCCURRENCE_DATE,
         'talkTime': TALK_TIME,
      } )


def Test_AddGuardiansTalkOccurrence_TestSaveFailure_ExpectCouldNotAddFailure(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'occurrence_exists',
      lambda *_args, **_kwargs: False )
   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'save_occurrence',
      lambda *_args, **_kwargs: False )

   success, failure = GuardiansCoordinator.add_guardians_talk_occurrence(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      talk_times=[ ADDED_TALK_TIME ],
      enclosure_name=None )

   assert success is False
   assert failure == ApiOperationFailure(
      error_type=ApiErrorType.COULD_NOT_ADD_GUARDIANS_TALK_OCCURRENCE,
      params={
         'talk': TALK_NAME,
         'location': TALK_LOCATION,
         'date': OCCURRENCE_DATE,
      } )


def Test_AddGuardiansTalkOccurrence_TestNewOccurrence_ExpectSaved(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   saved_talk_times: list[ str ] = []

   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'occurrence_exists',
      lambda *_args, **_kwargs: False )

   def save_occurrence(
         _conn: Types.Connection,
         occurrence: GuardiansTalkOccurrenceInput,
   ) -> bool:
      saved_talk_times.append( occurrence.talk_time )
      return True

   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'save_occurrence',
      save_occurrence )

   success, failure = GuardiansCoordinator.add_guardians_talk_occurrence(
      talk=TALK_NAME,
      location=TALK_LOCATION,
      date=OCCURRENCE_DATE,
      talk_times=[ ADDED_TALK_TIME ],
      enclosure_name=None )

   assert success is True
   assert failure is None
   assert saved_talk_times == [ ADDED_TALK_TIME ]


def Test_GetGuardiansTalkScheduleTimes_TestUnsortedProviderTimes_ExpectSorted(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'fetch_schedule_times',
      lambda *_args, **_kwargs: [ TIME_3_30_PM, TALK_TIME ] )

   guardians_talk_schedule_times = GuardiansCoordinator.get_guardians_talk_schedule_times(
      TALK_NAME,
      TALK_LOCATION,
      enclosure_name=None )

   assert guardians_talk_schedule_times == [ TALK_TIME, TIME_3_30_PM ]
