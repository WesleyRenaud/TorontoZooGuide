from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.itinerary.conflicts.itinerary_unschedule_requirements import ItineraryUnscheduleRequirements
from api.itinerary.data_access.itinerary_save_input import ItinerarySaveInput
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.operations.itinerary_save_context import ItinerarySaveContext
from api.itinerary.operations.itinerary_save_warning_checker import ItinerarySaveWarningChecker
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItinerarySaveIssueItemType
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_14 = DateValues.date_key_string( date( 2026, 6, 14 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )

SAVE_INPUT = ItinerarySaveInput(
   date=date( 2026, 6, 15 ),
   arrival_time=DateValues.time_key_string( time( 8, 30 ) ),
   departure_time=DateValues.time_key_string( time( 17, 0 ) ),
)

VALIDATED_ITINERARY = ValidatedItinerary(
   arrival_time=DateValues.display_time_string( time( 8, 30 ) ),
   departure_time=TIME_5_00_PM,
   animals=[],
   attractions=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
)

CONTROLLER_KWARGS = {
   'animal_coordinator': AnimalCoordinator,
   'attraction_coordinator': AttractionCoordinator,
   'guardians_coordinator': GuardiansCoordinator,
   'wild_encounter_coordinator': WildEncounterCoordinator,
   'visit_date_temp': None,
}


def _save_context(
      conn: sqlite3.Connection,
      *,
      saved_itinerary: SavedItinerary | None = None,
      validated_itinerary: ValidatedItinerary = VALIDATED_ITINERARY,
      unschedule_requirements: ItineraryUnscheduleRequirements | None = None ) -> ItinerarySaveContext:
   return ItinerarySaveContext(
      conn=conn,
      save_input=SAVE_INPUT,
      validated_itinerary=validated_itinerary,
      current_itinerary=ItineraryBuilder.empty(),
      old_visit_date=DATE_2026_06_14,
      saved_itinerary=saved_itinerary,
      unschedule_requirements=(
         unschedule_requirements
         or ItineraryUnscheduleRequirements( talks=[], encounters=[] ) ),
      itinerary_controller_kwargs=CONTROLLER_KWARGS )


def _base_warning_stubs( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ZooHoursProvider.fetch_zoo_hours_record',
      lambda conn, date_value: object() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.EarlyAdmissionWarningBuilder.is_required',
      lambda conn, arrival_time, zoo_hours_record, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ShortVisitWarningBuilder.is_required',
      lambda conn, arrival_time, departure_time, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.VisitWindowOverflowWarningBuilder.build',
      lambda *args, **kwargs: None )


def _error_result_from_status(
      conn: sqlite3.Connection,
      status: ItineraryErrorType,
      controller_kwargs: dict[ str, object ],
      **kwargs: object ) -> ItinerarySaveResult:
   return ItinerarySaveResult(
      status=status,
      reasons=kwargs.get( 'reasons', [] ),
      suppressed_warnings=kwargs.get( 'suppressed_warnings', [] ),
      itinerary=ItineraryBuilder.empty() )


@pytest.fixture
def warning_checker_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_Check_TestEarlyAdmissionRequired_ExpectWarningResult(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   status = ItineraryErrorType.EARLY_ADMISSION_REQUIRES_MEMBERSHIP
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ZooHoursProvider.fetch_zoo_hours_record',
      lambda conn, date_value: object() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.EarlyAdmissionWarningBuilder.is_required',
      lambda conn, arrival_time, zoo_hours_record, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=False,
      confirming_early_admission=False,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == status
   assert updated_context.suppressed_warnings == []


def Test_Check_TestShortVisitRequired_ExpectWarningResult(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   status = ItineraryErrorType.ARRIVAL_DEPARTURE_TOO_CLOSE
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ZooHoursProvider.fetch_zoo_hours_record',
      lambda conn, date_value: object() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.EarlyAdmissionWarningBuilder.is_required',
      lambda conn, arrival_time, zoo_hours_record, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ShortVisitWarningBuilder.is_required',
      lambda conn, arrival_time, departure_time, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=False,
      confirming_early_admission=False,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == status
   assert updated_context.suppressed_warnings == []


def Test_Check_TestOverflowRequired_ExpectWarningResult(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   status = ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS
   overflow_warning = ItinerarySaveResult(
      status=status,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.VisitWindowOverflowWarningBuilder.build',
      lambda *args, **kwargs: overflow_warning )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=False,
      confirming_early_admission=False,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is overflow_warning
   assert warning.status == status
   assert updated_context.suppressed_warnings == []


def Test_Check_TestOverflowConfirmedDropAll_ExpectNoWarning(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 10, 0 ) ),
      end_time=DateValues.display_time_string( time( 10, 30 ) ) )
   overflow_item = ItinerarySaveIssueItem(
      name=talk.name,
      start_time=talk.start_time,
      end_time=talk.end_time,
      item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
      overflow_end=None )
   overflow_warning = ItinerarySaveResult(
      status=ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
      reasons=[
         ItineraryResultReason(
            code=ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
            items=[ overflow_item ] ),
      ],
      itinerary=ItineraryBuilder.empty() )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.VisitWindowOverflowWarningBuilder.build',
      lambda *args, **kwargs: overflow_warning )
   context = _save_context(
      warning_checker_conn,
      validated_itinerary=ValidatedItinerary(
         arrival_time=DateValues.display_time_string( time( 11, 0 ) ),
         departure_time=DateValues.display_time_string( time( 13, 0 ) ),
         animals=[],
         attractions=[],
         guardians_talks=[ talk ],
         wild_encounters=[],
         events=[] ) )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      context,
      confirming_short_visit=False,
      confirming_early_admission=False,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False,
      confirming_visit_window_overflow=True,
      kept_visit_window_overflow_items=[] )

   assert warning is None
   assert updated_context.validated_itinerary.guardians_talks == []


def Test_Check_TestOverflowConfirmedThenShortVisit_ExpectTooClose(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   overflow_warning = ItinerarySaveResult(
      status=ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.VisitWindowOverflowWarningBuilder.build',
      lambda *args, **kwargs: overflow_warning )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ZooHoursProvider.fetch_zoo_hours_record',
      lambda conn, date_value: object() )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.EarlyAdmissionWarningBuilder.is_required',
      lambda conn, arrival_time, zoo_hours_record, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ShortVisitWarningBuilder.is_required',
      lambda conn, arrival_time, departure_time, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=False,
      confirming_early_admission=False,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False,
      confirming_visit_window_overflow=True )

   assert warning is not None
   assert warning.status == ItineraryErrorType.ARRIVAL_DEPARTURE_TOO_CLOSE
   assert updated_context.suppressed_warnings == []


def Test_Check_TestUnscheduleConfirmation_ExpectPendingReason(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_30_PM,
      location=AFRICA_SAVANNA )
   unschedule_warning = ItinerarySaveResult(
      status=ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
      reasons=[
         ItineraryResultReason(
            code=ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS ),
      ],
      itinerary=ItineraryBuilder.empty() )
   context = _save_context(
      warning_checker_conn,
      saved_itinerary=SavedItinerary(
         date_value=DATE_2026_06_14,
         arrival_time=TIME_9_00_AM,
         departure_time=TIME_5_00_PM,
      ),
      validated_itinerary=ValidatedItinerary(
         arrival_time=TIME_9_00_AM,
         departure_time=TIME_5_00_PM,
         animals=[],
         attractions=[],
         guardians_talks=[ talk ],
         wild_encounters=[],
         events=[],
      ),
      unschedule_requirements=ItineraryUnscheduleRequirements(
         talks=[ talk ],
         encounters=[] ) )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryUnscheduleConfirmationWarningBuilder.build',
      lambda *args, **kwargs: unschedule_warning )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.FixedTimeItemLongWaitWarningBuilder.has_unscheduled_listed_items',
      lambda validated_itinerary: False )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      context,
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == unschedule_warning.status
   assert warning.reasons == unschedule_warning.reasons
   assert updated_context.suppressed_warnings == []


def Test_Check_TestNoWarnings_ExpectNone(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.FixedTimeItemLongWaitWarningBuilder.has_unscheduled_listed_items',
      lambda validated_itinerary: False )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=True,
      confirming_wild_encounter_unschedule=True,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True,
      confirming_attraction_without_animal=True,
      overriding_conflicting_guardians_talks=False )

   assert warning is None
   assert updated_context.suppressed_warnings == []


def Test_Check_TestScheduleConflict_ExpectConflictResult(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conflict = ItinerarySaveResult(
      status=ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
      reasons=[],
      itinerary=ItineraryBuilder.empty() )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: conflict )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == conflict.status
   assert updated_context.suppressed_warnings == []


def Test_Check_TestGuardiansTalkWithoutAnimal_ExpectPendingReason(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_30_PM,
      location=AFRICA_SAVANNA )
   reason = ItineraryResultReason(
      code=ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.newly_added_without_matching_animal',
      lambda *args, **kwargs: [ talk ] )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.build_issue_from_talks',
      lambda talks: reason )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.FixedTimeItemLongWaitWarningBuilder.has_unscheduled_listed_items',
      lambda validated_itinerary: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=False,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == reason.code
   assert updated_context.suppressed_warnings == []


def Test_Check_TestAttractionWithoutAnimal_ExpectPendingReason(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   attraction = AttractionDiff(
      name=TestPlaces.attractions.SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   reason = ItineraryResultReason(
      code=ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.newly_added_without_matching_animal',
      lambda *args, **kwargs: [ attraction ] )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.build_issue_from_attractions',
      lambda attractions: reason )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.FixedTimeItemLongWaitWarningBuilder.has_unscheduled_listed_items',
      lambda validated_itinerary: True )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=True,
      confirming_attraction_without_animal=False,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == reason.code
   assert updated_context.suppressed_warnings == []


def Test_Check_TestLongWaitReason_ExpectPendingReason(
      warning_checker_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   reason = ItineraryResultReason(
      code=ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT )
   _base_warning_stubs( monkeypatch )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItineraryScheduleTimeConflictWarningBuilder.build',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.GuardiansTalkWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.AttractionWithoutAnimalWarningBuilder.is_required',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.FixedTimeItemLongWaitWarningBuilder.has_unscheduled_listed_items',
      lambda validated_itinerary: False )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.BulkRescheduleLongWaitSimulator.newly_added_reason',
      lambda *args, **kwargs: reason )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_save_warning_checker.ItinerarySaveContextBuilder.error_result',
      _error_result_from_status )

   updated_context, warning = ItinerarySaveWarningChecker.check(
      _save_context( warning_checker_conn ),
      confirming_short_visit=True,
      confirming_early_admission=True,
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=True,
      confirming_attraction_without_animal=True,
      overriding_conflicting_guardians_talks=False )

   assert warning is not None
   assert warning.status == reason.code
   assert updated_context.suppressed_warnings == []
