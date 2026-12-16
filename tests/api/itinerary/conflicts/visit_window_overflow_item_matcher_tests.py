from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.visit_window_overflow_item_matcher import VisitWindowOverflowItemMatcher
from api.itinerary.conflicts.visit_window_overflow_keep_item import VisitWindowOverflowKeepItem
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.shared.date_values import DateValues
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums import ItineraryVisitWindowOverflowEnd

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )

TALK_NAME = TestPlaces.animals.AFRICAN_LION
ATTRACTION_NAME = TestPlaces.attractions.SPLASH_ISLAND


def _talk_item() -> ItinerarySaveIssueItem:
   return ItinerarySaveIssueItem(
      name=TALK_NAME,
      start_time=TIME_10_00_AM,
      end_time=DateValues.display_time_string( time( 10, 30 ) ),
      item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
      overflow_end=ItineraryVisitWindowOverflowEnd.ARRIVAL )


def _attraction_item() -> ItinerarySaveIssueItem:
   return ItinerarySaveIssueItem(
      name=ATTRACTION_NAME,
      start_time=DateValues.display_time_string( time( 12, 30 ) ),
      end_time=DateValues.display_time_string( time( 14, 0 ) ),
      item_type=ItinerarySaveIssueItemType.ATTRACTION,
      overflow_end=ItineraryVisitWindowOverflowEnd.DEPARTURE )


def Test_Partition_TestKeepTalkDropAttraction_ExpectSplit() -> None:
   talk_item = _talk_item()
   attraction_item = _attraction_item()
   kept_items = [
      VisitWindowOverflowKeepItem(
         name=TALK_NAME,
         item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
         start_time=TIME_10_00_AM ),
   ]

   kept, dropped = VisitWindowOverflowItemMatcher.partition(
      [ talk_item, attraction_item ],
      kept_items )

   assert kept == [ talk_item ]
   assert dropped == [ attraction_item ]


def Test_Partition_TestEmptyKeepList_ExpectDropAll() -> None:
   overflow_items = [ _talk_item(), _attraction_item() ]

   kept, dropped = VisitWindowOverflowItemMatcher.partition(
      overflow_items,
      [] )

   assert kept == []
   assert dropped == overflow_items


def Test_Partition_TestKeepBoth_ExpectNoDrops() -> None:
   talk_item = _talk_item()
   attraction_item = _attraction_item()
   kept_items = [
      VisitWindowOverflowKeepItem(
         name=TALK_NAME,
         item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
         start_time=TIME_10_00_AM ),
      VisitWindowOverflowKeepItem(
         name=ATTRACTION_NAME,
         item_type=ItinerarySaveIssueItemType.ATTRACTION ),
   ]

   kept, dropped = VisitWindowOverflowItemMatcher.partition(
      [ talk_item, attraction_item ],
      kept_items )

   assert kept == [ talk_item, attraction_item ]
   assert dropped == []


def Test_IsKept_TestItemTypeMismatch_ExpectFalse() -> None:
   is_kept = VisitWindowOverflowItemMatcher.is_kept(
      _talk_item(),
      [
         VisitWindowOverflowKeepItem(
            name=TALK_NAME,
            item_type=ItinerarySaveIssueItemType.ATTRACTION,
            start_time=TIME_10_00_AM ),
      ] )

   assert is_kept is False


def Test_IsKept_TestStartTimeMismatch_ExpectFalse() -> None:
   is_kept = VisitWindowOverflowItemMatcher.is_kept(
      _talk_item(),
      [
         VisitWindowOverflowKeepItem(
            name=TALK_NAME,
            item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK,
            start_time=DateValues.display_time_string( time( 11, 0 ) ) ),
      ] )

   assert is_kept is False
