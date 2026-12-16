from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.visit_window_overflow_issue_finder import VisitWindowOverflowIssueFinder
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.results.itinerary_result_reason import ItineraryResultReason
from api.models import Attraction
from api.models import GuardiansTalk
from api.models import Itinerary
from api.models import WildEncounter
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums import ItineraryVisitWindowOverflowEnd
from api.shared.enums.position import Position

AFRICA_MEETING_SPOT = 'Africa Meeting Spot'
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

ARRIVAL_TIME = DateValues.display_time_string( time( 11, 0 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 13, 0 ) )
TALK_NAME = TestPlaces.animals.AFRICAN_LION
ENCOUNTER_NAME = TestPlaces.exhibits.AFRICAN_RAINFOREST
ATTRACTION_NAME = TestPlaces.attractions.SPLASH_ISLAND


def _talk(
      *,
      start_time: str,
      end_time: str,
      is_deleted: bool = False ) -> GuardiansTalkDiff:
   return GuardiansTalkDiff(
      name=TALK_NAME,
      is_deleted=is_deleted,
      start_time=start_time,
      end_time=end_time,
      location=AFRICA_SAVANNA )


def _find(
      arrival_time: str | None,
      departure_time: str | None,
      *,
      talks: list[ GuardiansTalkDiff ] | None = None,
      encounters: list[ WildEncounterDiff ] | None = None,
      attractions: list[ AttractionDiff ] | None = None ) -> list[ ItineraryResultReason ]:
   return VisitWindowOverflowIssueFinder.find(
      arrival_time,
      departure_time,
      guardians_talks=talks or [],
      wild_encounters=encounters or [],
      attractions=attractions or [] )


def _itinerary(
      *,
      guardians_talks: list[ GuardiansTalk ],
      wild_encounters: list[ WildEncounter ],
      attractions: list[ Attraction ] ) -> Itinerary:
   return ItineraryBuilder.build(
      date=DateValues.date_key_string( date( 2026, 6, 15 ) ),
      selected_exhibits=[],
      animals=[],
      attractions=attractions,
      transportations=[],
      transportation_stations=[],
      guardians_talks=guardians_talks,
      wild_encounters=wild_encounters,
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )


def Test_Find_TestBlankArrival_ExpectEmpty() -> None:
   talk = _talk( start_time=TIME_10_00_AM, end_time=TIME_10_30_AM )

   issues = _find( '', DEPARTURE_TIME, talks=[ talk ] )

   assert issues == []


def Test_Find_TestBlankDeparture_ExpectEmpty() -> None:
   talk = _talk( start_time=TIME_10_00_AM, end_time=TIME_10_30_AM )

   issues = _find( ARRIVAL_TIME, None, talks=[ talk ] )

   assert issues == []


def Test_Find_TestExactBounds_ExpectEmpty() -> None:
   talk = _talk( start_time=ARRIVAL_TIME, end_time=DEPARTURE_TIME )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, talks=[ talk ] )

   assert issues == []


def Test_Find_TestBeforeArrivalOnly_ExpectBeforeArrival() -> None:
   talk = _talk( start_time=TIME_10_00_AM, end_time=ARRIVAL_TIME )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, talks=[ talk ] )

   issue = issues[ Position.FIRST ]
   item = issue.items[ Position.FIRST ]

   assert len( issues ) == 1
   assert issue.code == ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS
   assert item.name == TALK_NAME
   assert item.start_time == talk.start_time
   assert item.end_time == talk.end_time
   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.ARRIVAL
   assert item.item_type == ItinerarySaveIssueItemType.GUARDIANS_TALK


def Test_Find_TestAfterDepartureOnly_ExpectAfterDeparture() -> None:
   encounter = WildEncounterDiff(
      name=ENCOUNTER_NAME,
      is_deleted=False,
      start_time=DEPARTURE_TIME,
      end_time=DateValues.display_time_string( time( 13, 30 ) ),
      meeting_spot=AFRICA_MEETING_SPOT )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, encounters=[ encounter ] )

   item = issues[ Position.FIRST ].items[ Position.FIRST ]

   assert item.name == ENCOUNTER_NAME
   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.DEPARTURE
   assert item.item_type == ItinerarySaveIssueItemType.WILD_ENCOUNTER


def Test_Find_TestPinchBothEnds_ExpectBothOverflowEnds() -> None:
   talk = _talk( start_time=TIME_10_00_AM, end_time=TIME_2_00_PM )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, talks=[ talk ] )

   item = issues[ Position.FIRST ].items[ Position.FIRST ]

   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.BOTH


def Test_Find_TestUnscheduledAttraction_ExpectEmpty() -> None:
   attraction = AttractionDiff(
      name=ATTRACTION_NAME,
      old_likelihood=None,
      new_likelihood=100 )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, attractions=[ attraction ] )

   assert issues == []


def Test_Find_TestTimedAttractionAfterDeparture_ExpectOverflow() -> None:
   attraction = AttractionDiff(
      name=ATTRACTION_NAME,
      old_likelihood=None,
      new_likelihood=100,
      start_time=DateValues.display_time_string( time( 12, 30 ) ),
      end_time=TIME_2_00_PM )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, attractions=[ attraction ] )

   item = issues[ Position.FIRST ].items[ Position.FIRST ]

   assert item.name == ATTRACTION_NAME
   assert item.item_type == ItinerarySaveIssueItemType.ATTRACTION
   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.DEPARTURE


def Test_Find_TestDeletedTalk_ExpectEmpty() -> None:
   talk = _talk(
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM,
      is_deleted=True )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, talks=[ talk ] )

   assert issues == []


def Test_Find_TestDeletedEncounter_ExpectEmpty() -> None:
   encounter = WildEncounterDiff(
      name=ENCOUNTER_NAME,
      is_deleted=True,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, encounters=[ encounter ] )

   assert issues == []


def Test_Find_TestInvalidTimeRange_ExpectEmpty() -> None:
   talk = _talk( start_time=TIME_2_00_PM, end_time=DEPARTURE_TIME )

   issues = _find( ARRIVAL_TIME, DEPARTURE_TIME, talks=[ talk ] )

   assert issues == []


def Test_FindFromItinerary_TestTalkBeforeArrival_ExpectOverflowWithLocation() -> None:
   itinerary = _itinerary(
      guardians_talks=[
         GuardiansTalk(
            name=TALK_NAME,
            location=AFRICA_SAVANNA,
            x_coord=0,
            y_coord=0,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_30_AM ),
      ],
      wild_encounters=[],
      attractions=[
         Attraction(
            name=ATTRACTION_NAME,
            free_with_admission=True,
            likelihood=100 ),
      ] )

   issues = VisitWindowOverflowIssueFinder.find_from_itinerary(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      itinerary )

   item = issues[ Position.FIRST ].items[ Position.FIRST ]

   assert len( issues[ Position.FIRST ].items ) == 1
   assert item.name == TALK_NAME
   assert item.location == AFRICA_SAVANNA
   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.ARRIVAL


def Test_FindFromItinerary_TestEncounterAfterDeparture_ExpectOverflowWithMeetingSpot() -> None:
   itinerary = _itinerary(
      guardians_talks=[],
      wild_encounters=[
         WildEncounter(
            name=ENCOUNTER_NAME,
            meeting_spot=AFRICA_MEETING_SPOT,
            link='',
            start_time=DateValues.display_time_string( time( 12, 45 ) ),
            end_time=DateValues.display_time_string( time( 13, 15 ) ) ),
      ],
      attractions=[] )

   issues = VisitWindowOverflowIssueFinder.find_from_itinerary(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      itinerary )

   item = issues[ Position.FIRST ].items[ Position.FIRST ]

   assert item.name == ENCOUNTER_NAME
   assert item.meeting_spot == AFRICA_MEETING_SPOT
   assert item.overflow_end == ItineraryVisitWindowOverflowEnd.DEPARTURE
