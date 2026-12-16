from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.warnings.visit_window_overflow_warning_builder import VisitWindowOverflowWarningBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums.position import Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION

ARRIVAL_TIME = DateValues.display_time_string( time( 11, 0 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 13, 0 ) )


def _validated_itinerary(
      talks: list[ GuardiansTalkDiff ] ) -> ValidatedItinerary:
   return ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=talks,
      wild_encounters=[],
      events=[] )


def Test_Build_TestOverflowTalk_ExpectWarningResult() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 10, 0 ) ),
      end_time=DateValues.display_time_string( time( 10, 30 ) ) )
   itinerary = ItineraryBuilder.empty()

   warning = VisitWindowOverflowWarningBuilder.build(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      _validated_itinerary( [ talk ] ),
      itinerary )

   assert warning is not None
   assert warning.status == ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS
   assert warning.itinerary is itinerary
   assert warning.reasons[ Position.FIRST ].items[ Position.FIRST ].name == talk.name


def Test_Build_TestExactBounds_ExpectNone() -> None:
   talk = GuardiansTalkDiff(
      name=AFRICAN_LION,
      is_deleted=False,
      start_time=ARRIVAL_TIME,
      end_time=DEPARTURE_TIME )

   warning = VisitWindowOverflowWarningBuilder.build(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      _validated_itinerary( [ talk ] ),
      ItineraryBuilder.empty() )

   assert warning is None
