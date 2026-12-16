from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums import ItineraryVisitWindowOverflowEnd

TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

def Test_FromGuardiansTalkDiff_TestTalk_ExpectIssueItemDict() -> None:
   talk = GuardiansTalkDiff(
      name=TestPlaces.animals.AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=DateValues.display_time_string( time( 14, 30 ) ),
      location=TestPlaces.exhibits.AFRICA_SAVANNA )

   issue_item = ItinerarySaveIssueItem.from_guardians_talk_diff( talk )
   result = issue_item.to_dict()

   assert result[ 'name' ] == talk.name
   assert result[ 'start_time' ] == talk.start_time
   assert result[ 'end_time' ] == talk.end_time
   assert result[ 'item_type' ] == ItinerarySaveIssueItemType.GUARDIANS_TALK
   assert result[ 'meeting_spot' ] == ''
   assert result[ 'location' ] == talk.location
   assert result[ 'link' ] == ''
   assert result[ 'overflow_end' ] is None


def Test_FromAttractionDiff_TestAttraction_ExpectIssueItemDict() -> None:
   attraction = AttractionDiff(
      name=TestPlaces.attractions.SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100,
      start_time=DateValues.display_time_string( time( 12, 0 ) ),
      end_time=DateValues.display_time_string( time( 12, 30 ) ) )
   overflow_end = ItineraryVisitWindowOverflowEnd.DEPARTURE

   issue_item = ItinerarySaveIssueItem.from_attraction_diff(
      attraction,
      overflow_end=overflow_end )
   result = issue_item.to_dict()

   assert result[ 'name' ] == attraction.name
   assert result[ 'start_time' ] == attraction.start_time
   assert result[ 'end_time' ] == attraction.end_time
   assert result[ 'item_type' ] == ItinerarySaveIssueItemType.ATTRACTION
   assert result[ 'overflow_end' ] == overflow_end.value


def Test_FromWildEncounterDiff_TestEncounter_ExpectIssueItemDict() -> None:
   encounter = WildEncounterDiff(
      name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=DateValues.display_time_string( time( 14, 45 ) ),
      meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
      link='https://www.torontozoo.com/tickets/weafricarainforest' )

   issue_item = ItinerarySaveIssueItem.from_wild_encounter_diff( encounter )
   result = issue_item.to_dict()

   assert result[ 'name' ] == encounter.name
   assert result[ 'start_time' ] == encounter.start_time
   assert result[ 'end_time' ] == encounter.end_time
   assert result[ 'item_type' ] == ItinerarySaveIssueItemType.WILD_ENCOUNTER
   assert result[ 'meeting_spot' ] == encounter.meeting_spot
   assert result[ 'location' ] == ''
   assert result[ 'link' ] == encounter.link
   assert result[ 'overflow_end' ] is None
