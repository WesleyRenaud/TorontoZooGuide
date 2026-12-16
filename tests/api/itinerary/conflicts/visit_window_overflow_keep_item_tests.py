from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.visit_window_overflow_keep_item import VisitWindowOverflowKeepItem
from api.shared.date_values import DateValues
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums.position import Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )

def Test_FromWire_TestTalk_ExpectKeepItem() -> None:
   keep_item = VisitWindowOverflowKeepItem.from_wire(
      {
         'name': AFRICAN_LION,
         'item_type': ItinerarySaveIssueItemType.GUARDIANS_TALK.value,
         'start_time': TIME_10_00_AM,
      } )

   assert keep_item.name == AFRICAN_LION
   assert keep_item.item_type == ItinerarySaveIssueItemType.GUARDIANS_TALK
   assert keep_item.start_time == TIME_10_00_AM


def Test_FromWire_TestAttractionWithoutStart_ExpectKeepItem() -> None:
   keep_item = VisitWindowOverflowKeepItem.from_wire(
      {
         'name': SPLASH_ISLAND,
         'item_type': ItinerarySaveIssueItemType.ATTRACTION.value,
      } )

   assert keep_item.name == SPLASH_ISLAND
   assert keep_item.item_type == ItinerarySaveIssueItemType.ATTRACTION
   assert keep_item.start_time is None


def Test_FromWires_TestItems_ExpectParsedItems() -> None:
   keep_items = VisitWindowOverflowKeepItem.from_wires(
      [
         {
            'name': AFRICAN_LION,
            'item_type': ItinerarySaveIssueItemType.GUARDIANS_TALK.value,
            'start_time': TIME_10_00_AM,
         },
         {
            'name': SPLASH_ISLAND,
            'item_type': ItinerarySaveIssueItemType.ATTRACTION.value,
         },
      ] )

   assert len( keep_items ) == 2
   assert keep_items[ Position.FIRST ].name == AFRICAN_LION
   assert keep_items[ Position.SECOND ].name == SPLASH_ISLAND


def Test_FromWires_TestNone_ExpectEmpty() -> None:
   keep_items = VisitWindowOverflowKeepItem.from_wires( None )

   assert keep_items == []
