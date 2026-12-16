from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.scheduling.fixed_time_activity_rescheduler import FixedTimeActivityRescheduler
from api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler import GuardiansTalkItineraryItemScheduler
from api.itinerary.scheduling.items.itinerary_save_result_builder import ItinerarySaveResultBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType

AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
NORTH_AMERICAN_RIVER_OTTER = 'North American River Otter'
TIME_14_00 = DateValues.time_key_string( time( 14, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_15_PM = DateValues.display_time_string( time( 14, 15 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TURTLE_TALK = 'Turtle Talk'

SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_20,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
)

TALK_KEY = GuardiansTalkScheduleItemKey(
   name=TURTLE_TALK,
   start_time=TIME_14_00,
)

TALK_DIFF = GuardiansTalkDiff(
   name=TURTLE_TALK,
   is_deleted=False,
   start_time=TIME_2_00_PM,
   end_time=TIME_2_15_PM,
   location=AMERICAS_PAVILION,
)

OTTER_TALK_KEY = GuardiansTalkScheduleItemKey(
   name=NORTH_AMERICAN_RIVER_OTTER,
   start_time=TIME_14_00,
)

OTTER_TALK_DIFF = GuardiansTalkDiff(
   name=NORTH_AMERICAN_RIVER_OTTER,
   is_deleted=False,
   start_time=TIME_2_00_PM,
   end_time=DateValues.display_time_string( time( 14, 30 ) ),
   location=AMERICAS_PAVILION,
)

ITINERARY_CONTEXT = {
   'guardians_coordinator': GuardiansCoordinator,
}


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


def Test_Schedule_TestMissingVisitDate_ExpectItineraryDateNotSet(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=None,
         arrival_time=None,
         departure_time=None ) )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.ITINERARY_DATE_NOT_SET


def Test_Schedule_TestAlreadyScheduledTalk_ExpectItemAlreadyScheduled(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_20,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
         guardians_talk_rows=[
            ItineraryGuardiansTalkRecord(
               talk_name=TURTLE_TALK,
               start_time=TIME_2_00_PM,
               end_time=TIME_2_15_PM,
               is_deleted=False,
            ),
         ],
      ) )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.ITEM_ALREADY_SCHEDULED


def Test_Schedule_TestTalkNotOnDaySchedule_ExpectTypedError(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: GuardiansTalkDiff(
         name=TURTLE_TALK,
         is_deleted=True ) )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.ACTIVITY_NOT_ON_DAY_SCHEDULE


def Test_Schedule_TestOverlapWithoutConfirmation_ExpectUnscheduleWarning(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.is_required_for_talk',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk',
      lambda *args, **kwargs: None )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS


def Test_Schedule_TestOverlapWithConfirmation_ExpectBulkReschedule(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   reschedule_called = False
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=DateValues.display_time_string( time( 9, 0 ) ),
      departure_time=TIME_5_00_PM,
   )

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: OTTER_TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.is_required_for_talk',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_insert_scheduled_guardians_talk',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ScheduledActivityVisitTimesCoverer.cover_for_activity',
      lambda *args, **kwargs: None )

   def reschedule_after_add(
         *args: object,
         **kwargs: object ) -> ItinerarySaveResult:
      nonlocal reschedule_called
      reschedule_called = True
      return ItinerarySaveResult(
         status=ItineraryErrorType.SUCCESS,
         reasons=[],
         itinerary=ItineraryBuilder.empty() )

   monkeypatch.setattr(
      FixedTimeActivityRescheduler,
      'reschedule_after_add',
      reschedule_after_add )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      OTTER_TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=True,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.SUCCESS
   assert reschedule_called


def Test_Schedule_TestValidTalk_ExpectCoverForActivity(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: False )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_insert_scheduled_guardians_talk',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'persist_walk_route',
      lambda conn, **context: None )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'success_result',
      lambda conn, **context: ItinerarySaveResult(
         status=ItineraryErrorType.SUCCESS,
         reasons=[],
         itinerary=ItineraryBuilder.empty() ) )

   def cover_for_activity(
         conn: sqlite3.Connection,
         *,
         start_time: str,
         end_time: str,
         current_arrival_time: str | None,
         current_departure_time: str | None,
         itinerary_context: dict[ str, object ],
         seed_if_complete: bool = True ) -> None:
      captured[ 'cover' ] = {
         'start_time': start_time,
         'end_time': end_time,
      }

   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ScheduledActivityVisitTimesCoverer.cover_for_activity',
      cover_for_activity )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.SUCCESS
   assert captured[ 'cover' ] == {
      'start_time': TIME_2_00_PM,
      'end_time': TIME_2_15_PM,
   }


def Test_GuardiansTalkDiffForSavedItineraryDay_TestCoordinatorLookup_ExpectDiff(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   talk_payload = {
      'name': TURTLE_TALK,
      'start_time': TIME_2_00_PM,
      'end_time': TIME_2_15_PM,
      'location': AMERICAS_PAVILION,
      'is_deleted': False,
   }
   captured: dict[ str, object ] = {}

   def get_guardians_talk_on_day_schedule( **kwargs: object ) -> dict[ str, object ]:
      captured.update( kwargs )
      return talk_payload

   monkeypatch.setattr(
      GuardiansCoordinator,
      'get_guardians_talk_on_day_schedule',
      get_guardians_talk_on_day_schedule )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ScheduledOccurrenceBuilder.guardians_talk',
      lambda name, talk, enclosure_name=None: GuardiansTalkDiff(
         name=name,
         is_deleted=False,
         start_time=talk[ 'start_time' ],
         end_time=talk[ 'end_time' ],
         location=talk[ 'location' ] ) )

   result = GuardiansTalkItineraryItemScheduler._guardians_talk_diff_for_saved_itinerary_day(
      SAVED_ITINERARY,
      TALK_KEY,
      GuardiansCoordinator )

   assert result.name == TURTLE_TALK
   assert result.start_time == TIME_2_00_PM
   assert captured[ 'talk_name' ] == TURTLE_TALK
   assert captured[ 'month' ] == 6
   assert captured[ 'day' ] == 20
   assert captured[ 'year' ] == 2026


def Test_InsertScheduledGuardiansTalk_TestInsertFailed_ExpectSaveFailed(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ScheduleItineraryItemProvider.insert_itinerary_guardians_talk',
      lambda *args, **kwargs: False )

   result = GuardiansTalkItineraryItemScheduler._insert_scheduled_guardians_talk(
      scheduler_conn,
      guardians_talk_key=TALK_KEY,
      guardians_talk_diff=TALK_DIFF,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is not None
   assert result.status == ItineraryErrorType.SAVE_FAILED


def Test_Schedule_TestWithoutAnimalWarning_ExpectPendingReason(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.is_required_for_talk',
      lambda *args, **kwargs: True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.build_issue_from_talks',
      lambda talks: ItineraryResultReason(
         code=ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk',
      lambda *args, **kwargs: None )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=False )

   assert result.status == ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL


def Test_Schedule_TestLongWaitWarning_ExpectPendingReason(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.is_required_for_talk',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk',
      lambda *args, **kwargs: ItineraryResultReason(
         code=ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT ) )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=False,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT


def Test_Schedule_TestInsertError_ExpectSaveFailed(
      scheduler_conn: sqlite3.Connection,
      stub_save_result: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_guardians_talk_diff_for_saved_itinerary_day',
      lambda *args, **kwargs: TALK_DIFF )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap',
      lambda saved_itinerary, talks: False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.GuardiansTalkWithoutAnimalWarningBuilder.is_required_for_talk',
      lambda *args, **kwargs: False )
   monkeypatch.setattr(
      GuardiansTalkItineraryItemScheduler,
      '_insert_scheduled_guardians_talk',
      lambda *args, **kwargs: ItinerarySaveResult(
         status=ItineraryErrorType.SAVE_FAILED,
         reasons=[],
         itinerary=ItineraryBuilder.empty() ) )

   result = GuardiansTalkItineraryItemScheduler.schedule(
      scheduler_conn,
      TALK_KEY,
      itinerary_context=ITINERARY_CONTEXT,
      confirming_guardians_talk_unschedule=False,
      confirming_fixed_time_item_long_wait=True,
      confirming_guardians_talk_without_animal=True )

   assert result.status == ItineraryErrorType.SAVE_FAILED


def Test_InsertScheduledGuardiansTalk_TestInsertSucceeded_ExpectNone(
      scheduler_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.items.guardians_talk_itinerary_item_scheduler.ScheduleItineraryItemProvider.insert_itinerary_guardians_talk',
      lambda *args, **kwargs: True )

   result = GuardiansTalkItineraryItemScheduler._insert_scheduled_guardians_talk(
      scheduler_conn,
      guardians_talk_key=TALK_KEY,
      guardians_talk_diff=TALK_DIFF,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is None
