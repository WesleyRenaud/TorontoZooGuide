from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.schedule_time_conflict_issue_finder import ScheduleTimeConflictIssueFinder
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType, Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_30_PM = DateValues.display_time_string( time( 13, 30 ) )
TIME_1_45_PM = DateValues.display_time_string( time( 13, 45 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
TIME_2_45_PM = DateValues.display_time_string( time( 14, 45 ) )
WILD_ENCOUNTER_AFRICA_MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT
WILD_ENCOUNTER_EURASIA_MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT

def Test_ScheduleTimeRange_TestInvalidEndBeforeStart_ExpectNone() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_1_00_PM,
      location=AFRICA_SAVANNA )

   schedule_range = ScheduleTimeConflictIssueFinder._schedule_time_range( talk )

   assert schedule_range is None


def Test_Find_TestOverlappingTalkAndEncounter_ExpectConflictIssue() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=TIME_12_30_PM,
      location=AFRICA_SAVANNA )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 12, 15 ) ),
      end_time=TIME_1_00_PM )

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   issue = issues[ Position.FIRST ]

   assert len( issues ) == 1
   assert issue.code == ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT
   assert [ item.name for item in issue.items ] == [ talk.name, encounter.name ]


def Test_Find_TestNonOverlapping_ExpectEmpty() -> None:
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

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   assert issues == []


def Test_Find_TestDeletedTalk_ExpectIgnored() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=True,
      start_time=TIME_12_00_PM,
      end_time=TIME_12_30_PM )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=DateValues.display_time_string( time( 12, 45 ) ) )

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   assert issues == []


def Test_Find_TestGroupedMutualOverlap_ExpectSingleConflictGroup() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_30_PM,
      location=AFRICA_SAVANNA )
   rainforest = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_45_PM,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT )
   kangaroo = WildEncounterDiff(
      name='Kangaroo',
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_45_PM,
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT )

   issues = ScheduleTimeConflictIssueFinder.find(
      [ talk ],
      [ rainforest, kangaroo ] )

   issue = issues[ Position.FIRST ]

   assert len( issues ) == 1
   assert issue.code == ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT
   assert { item.name for item in issue.items } == {
      talk.name,
      rainforest.name,
      kangaroo.name,
   }


def Test_Find_TestOverlappingEncountersOnly_ExpectConflictIssue() -> None:
   rainforest = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT )
   kangaroo = WildEncounterDiff(
      name='Kangaroo',
      is_deleted=False,
      start_time=TIME_2_30_PM,
      end_time=DateValues.display_time_string( time( 15, 15 ) ),
      meeting_spot=WILD_ENCOUNTER_EURASIA_MEETING_SPOT )

   issues = ScheduleTimeConflictIssueFinder.find( [], [ rainforest, kangaroo ] )

   issue = issues[ Position.FIRST ]

   assert len( issues ) == 1
   assert { item.name for item in issue.items } == {
      rainforest.name,
      kangaroo.name,
   }


def Test_Find_TestPartialTalkEncounterOverlap_ExpectConflictIssue() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_1_30_PM,
      end_time=TIME_2_00_PM,
      location=AFRICA_SAVANNA )
   encounter = WildEncounterDiff(
      name=TestPlaces.animals.GRIZZLY_BEAR,
      is_deleted=False,
      start_time=TIME_1_00_PM,
      end_time=TIME_1_45_PM,
      meeting_spot='Wild Encounter - Americas Meeting Spot' )

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   issue = issues[ Position.FIRST ]

   assert len( issues ) == 1
   assert issue.code == ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT
   assert { item.name for item in issue.items } == {
      talk.name,
      encounter.name,
   }


def Test_Find_TestTurtleTalkRhinoEncounterAt1400_ExpectConflictIssue() -> None:
   talk = GuardiansTalkDiff(
      name='Nile Soft-Shelled Turtle',
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_30_PM,
      location=TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION )
   encounter = WildEncounterDiff(
      name='Guardians of White Rhinos',
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://example.com/rhino' )

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   issue = issues[ Position.FIRST ]

   assert len( issues ) == 1
   assert issue.code == ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT
   assert { item.name for item in issue.items } == {
      talk.name,
      encounter.name,
   }


def Test_Find_TestLionTalkRainforestEncounter_ExpectIssueDict() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_30_PM,
      location=AFRICA_SAVANNA )
   encounter = WildEncounterDiff(
      name=AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM,
      meeting_spot=WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://www.torontozoo.com/tickets/weafricarainforest' )
   expected_issue = ItineraryResultReason(
      code=ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
      items=[
         ItinerarySaveIssueItem.from_guardians_talk_diff( talk ),
         ItinerarySaveIssueItem.from_wild_encounter_diff( encounter ),
      ] )

   issues = ScheduleTimeConflictIssueFinder.find( [ talk ], [ encounter ] )

   assert [ issue.to_dict() for issue in issues ] == [ expected_issue.to_dict() ]
