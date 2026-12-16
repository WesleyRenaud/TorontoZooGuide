from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.scheduling.unscheduling.guardians_talk_schedule_trimmer import GuardiansTalkScheduleTrimmer
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums.position import Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
GRIZZLY_BEAR = TestPlaces.animals.GRIZZLY_BEAR
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_30_PM = DateValues.display_time_string( time( 13, 30 ) )
TIME_1_45_PM = DateValues.display_time_string( time( 13, 45 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_15_PM = DateValues.display_time_string( time( 14, 15 ) )
TIME_3_00_PM = DateValues.display_time_string( time( 15, 0 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )

def Test_Apply_TestWildEncounterBlocker_ExpectTalkShiftedAfterEncounter() -> None:
   encounter = WildEncounterDiff(
      name=GRIZZLY_BEAR,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_45_PM,
      meeting_spot='Spot',
      link='' )
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_1_30_PM,
      end_time=TIME_2_00_PM,
      location=AFRICA_SAVANNA )

   trimmed_talks = GuardiansTalkScheduleTrimmer.apply( [ talk ], [ encounter ] )

   assert trimmed_talks[ Position.FIRST ].start_time == encounter.end_time
   assert trimmed_talks[ Position.FIRST ].end_time == talk.end_time


def Test_Apply_TestEarlierTalkPrecedence_ExpectLaterTalkShifted() -> None:
   first_talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_1_30_PM,
      end_time=TIME_2_00_PM,
      location=AFRICA_SAVANNA )
   second_talk = GuardiansTalkDiff(
      name=TestPlaces.animals.AMUR_TIGER,
      is_deleted=False,
      start_time=TIME_1_45_PM,
      end_time=TIME_2_15_PM,
      location=TestPlaces.exhibits.EURASIA_WILDS )

   trimmed_talks = GuardiansTalkScheduleTrimmer.apply(
      [ first_talk, second_talk ],
      [],
   )

   assert trimmed_talks[ Position.FIRST ].start_time == first_talk.start_time
   assert trimmed_talks[ Position.FIRST ].end_time == first_talk.end_time
   assert trimmed_talks[ Position.SECOND ].start_time == first_talk.end_time
   assert trimmed_talks[ Position.SECOND ].end_time == second_talk.end_time


def Test_TrimRangeAgainstBlocker_TestBlockerCoversStart_ExpectShiftedStart() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( TIME_1_00_PM )
   blocker_end = DateValues.time_value_in_minutes( TIME_2_15_PM )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      start=talk_start,
      end=talk_end,
      blocker_start=blocker_start,
      blocker_end=blocker_end )

   assert ( start, end ) == ( blocker_end, talk_end )


def Test_TrimRangeAgainstBlocker_TestBlockerCoversEnd_ExpectShiftedEnd() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( TIME_2_15_PM )
   blocker_end = DateValues.time_value_in_minutes( TIME_3_30_PM )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      start=talk_start,
      end=talk_end,
      blocker_start=blocker_start,
      blocker_end=blocker_end )

   assert ( start, end ) == ( talk_start, blocker_start )


def Test_TrimRangeAgainstBlocker_TestNoOverlap_ExpectUnchanged() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( DateValues.display_time_string( time( 11, 40 ) ) )
   blocker_end = DateValues.time_value_in_minutes( TIME_1_00_PM )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      start=talk_start,
      end=talk_end,
      blocker_start=blocker_start,
      blocker_end=blocker_end )

   assert ( start, end ) == ( talk_start, talk_end )


def Test_TrimRangeAgainstBlocker_TestFullyCovered_ExpectValueError() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( TIME_1_00_PM )
   blocker_end = DateValues.time_value_in_minutes( TIME_3_30_PM )

   with pytest.raises( ValueError ):
      GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
         start=talk_start,
         end=talk_end,
         blocker_start=blocker_start,
         blocker_end=blocker_end )


def Test_TrimRangeAgainstBlocker_TestInternalBlocker_ExpectShiftedToAfterBlocker() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( TIME_2_00_PM )
   blocker_end = DateValues.time_value_in_minutes( DateValues.display_time_string( time( 14, 30 ) ) )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      start=talk_start,
      end=talk_end,
      blocker_start=blocker_start,
      blocker_end=blocker_end )

   assert ( start, end ) == ( blocker_end, talk_end )


def Test_TrimTimes_TestFullyConsumed_ExpectNoRemainingTimeError() -> None:
   encounter = WildEncounterDiff(
      name=GRIZZLY_BEAR,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_2_00_PM,
      meeting_spot='Spot',
      link='' )

   with pytest.raises( ValueError ):
      GuardiansTalkScheduleTrimmer.trim_times(
         DateValues.display_time_string( time( 13, 15 ) ),
         TIME_1_45_PM,
         [ encounter ] )


def Test_Apply_TestDeletedTalk_ExpectPassthrough() -> None:
   deleted_talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=True,
      start_time=TIME_1_30_PM,
      end_time=TIME_2_00_PM,
      location=AFRICA_SAVANNA )

   trimmed_talks = GuardiansTalkScheduleTrimmer.apply( [ deleted_talk ], [] )

   assert trimmed_talks == [ deleted_talk ]


def Test_TrimRangeAgainstBlocker_TestMiddleOverlap_ExpectLaterSegment() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_00_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   blocker_end = DateValues.time_value_in_minutes( TIME_2_00_PM )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      talk_start,
      talk_end,
      blocker_start=blocker_start,
      blocker_end=blocker_end )

   assert ( start, end ) == ( blocker_end, talk_end )


def Test_TrimTimes_TestEmptyRangeAfterTrim_ExpectNoRemainingTimeError(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      GuardiansTalkScheduleTrimmer,
      'trim_range_against_blocker',
      lambda start, end, blocker_start, blocker_end: ( end, end ) )

   encounter = WildEncounterDiff(
      name=GRIZZLY_BEAR,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_45_PM,
      meeting_spot='Spot',
      link='' )

   with pytest.raises( ValueError ):
      GuardiansTalkScheduleTrimmer.trim_times(
         TIME_1_30_PM,
         TIME_2_00_PM,
         [ encounter ] )


def Test_TrimRangeAgainstBlocker_TestBlockerEndsAtTalkEnd_ExpectEarlierSegment() -> None:
   talk_start = DateValues.time_value_in_minutes( TIME_1_30_PM )
   talk_end = DateValues.time_value_in_minutes( TIME_3_00_PM )
   blocker_start = DateValues.time_value_in_minutes( DateValues.display_time_string( time( 14, 10 ) ) )

   start, end = GuardiansTalkScheduleTrimmer.trim_range_against_blocker(
      start=talk_start,
      end=talk_end,
      blocker_start=blocker_start,
      blocker_end=talk_end )

   assert ( start, end ) == ( talk_start, blocker_start )
