from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator import BulkRescheduleLongWaitSimulator
from api.itinerary.warnings.guardians_talk_long_wait_warning_builder import GuardiansTalkLongWaitWarningBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType


ZEBRA_TALK = TestPlaces.animals.GREVYS_ZEBRA
MEERKAT_TALK = 'Slender-Tailed Meerkat'


def Test_ReasonAfterAddingWithSimulatedBulk_TestNotIsolated_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'is_isolated_after_adding',
      lambda *args, **kwargs: False )
   talk = GuardiansTalkDiff( name=ZEBRA_TALK, is_deleted=False )
   itinerary_context: dict = {}

   issue = GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk(
      None,
      talk,
      itinerary_context=itinerary_context )

   assert issue is None


def Test_ReasonAfterAddingWithSimulatedBulk_TestIsolated_ExpectIssue(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'is_isolated_after_adding',
      lambda *args, **kwargs: True )
   start_time = DateValues.display_time_string( time( 13, 0 ) )
   duration_minutes = 30
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ) )
   itinerary_context: dict = {}

   issue = GuardiansTalkLongWaitWarningBuilder.reason_after_adding_with_simulated_bulk(
      None,
      talk,
      itinerary_context=itinerary_context )

   assert issue is not None
   assert issue.code == ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT
