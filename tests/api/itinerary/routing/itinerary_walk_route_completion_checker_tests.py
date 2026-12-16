from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_walk_route_completion_checker import ItineraryWalkRouteCompletionChecker
from api.models import Animal
from api.shared.date_values import DateValues


VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )

SCHEDULED_LION = Animal(
   species=TestPlaces.animals.AFRICAN_LION,
   exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
   start_time=DateValues.display_time_string( time( 10, 0 ) ),
   end_time=DateValues.display_time_string( time( 10, 30 ) ),
)

UNSCHEDULED_CHEETAH = Animal(
   species=TestPlaces.animals.CHEETAH,
   exhibit=TestPlaces.exhibits.INDO_MALAYA_OUTDOOR,
)


def Test_ShouldAppendReturnToEntranceLeg_TestPartialSchedule_ExpectFalse() -> None:
   partial_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[ SCHEDULED_LION, UNSCHEDULED_CHEETAH ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )

   should_append = ItineraryWalkRouteCompletionChecker.should_append_return_to_entrance_leg(
      partial_itinerary )

   assert should_append is False


def Test_ShouldAppendReturnToEntranceLeg_TestCompleteSchedule_ExpectTrue() -> None:
   complete_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[ SCHEDULED_LION ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )

   should_append = ItineraryWalkRouteCompletionChecker.should_append_return_to_entrance_leg(
      complete_itinerary )

   assert should_append is True
