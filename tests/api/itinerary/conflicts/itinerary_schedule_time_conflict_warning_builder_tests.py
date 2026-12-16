from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.itinerary_schedule_time_conflict_warning_builder import ItineraryScheduleTimeConflictWarningBuilder
from api.itinerary.conflicts.schedule_time_conflict_issue_finder import ScheduleTimeConflictIssueFinder
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums.position import Position

AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_15_PM = DateValues.display_time_string( time( 12, 15 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_45_PM = DateValues.display_time_string( time( 14, 45 ) )

def Test_Build_TestOverlappingWithoutOverride_ExpectConflictResult() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=TIME_12_30_PM )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_12_15_PM,
      end_time=TIME_1_00_PM )
   itinerary = ItineraryBuilder.empty()
   conflict_issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   result = ItineraryScheduleTimeConflictWarningBuilder.build(
      [ talk ],
      [ encounter ],
      itinerary,
      overriding_conflicting_guardians_talks=False )

   assert result is not None
   assert result.status == ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT
   assert result.reasons == conflict_issues
   assert result.itinerary is itinerary


def Test_Build_TestOverlappingWithoutOverride_ExpectFullIssueDict() -> None:
   talk = GuardiansTalkDiff(
      name=TestPlaces.animals.AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=DateValues.display_time_string( time( 14, 30 ) ),
      location=TestPlaces.exhibits.AFRICA_SAVANNA )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM,
      meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://www.torontozoo.com/tickets/weafricarainforest' )
   expected_issue = ItineraryResultReason(
      code=ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
      items=[
         ItinerarySaveIssueItem.from_guardians_talk_diff( talk ),
         ItinerarySaveIssueItem.from_wild_encounter_diff( encounter ),
      ] )

   result = ItineraryScheduleTimeConflictWarningBuilder.build(
      [ talk ],
      [ encounter ],
      ItineraryBuilder.empty(),
      overriding_conflicting_guardians_talks=False )

   assert result is not None
   assert result.status == ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT
   assert [ issue.to_dict() for issue in result.reasons ] == [
      expected_issue.to_dict(),
   ]
   assert result.reasons[ Position.FIRST ].items[ Position.FIRST ].name == talk.name


def Test_Build_TestOverlappingWithOverride_ExpectNone() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=TIME_12_30_PM )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_12_15_PM,
      end_time=TIME_1_00_PM )

   result = ItineraryScheduleTimeConflictWarningBuilder.build(
      [ talk ],
      [ encounter ],
      ItineraryBuilder.empty(),
      overriding_conflicting_guardians_talks=True )

   assert result is None


def Test_Build_TestNoConflict_ExpectNone() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 10, 0 ) ),
      end_time=DateValues.display_time_string( time( 10, 30 ) ) )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM )

   result = ItineraryScheduleTimeConflictWarningBuilder.build(
      [ talk ],
      [ encounter ],
      ItineraryBuilder.empty(),
      overriding_conflicting_guardians_talks=False )

   assert result is None
