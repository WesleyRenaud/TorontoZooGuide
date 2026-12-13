from __future__ import annotations

from api.itinerary.validation.itinerary_schedule_time_order_validator import ItineraryScheduleTimeOrderValidator

TIME_10_00 = '10:00'
TIME_17_00 = '17:00'

def Test_DepartureFollowsArrival_TestArrivalUnset_ExpectTrue() -> None:
   arrival = TIME_10_00
   departure = None

   follows = ItineraryScheduleTimeOrderValidator.departure_follows_arrival(
      arrival,
      departure )

   assert follows is True


def Test_DepartureFollowsArrival_TestDepartureUnset_ExpectTrue() -> None:
   arrival = None
   departure = TIME_17_00

   follows = ItineraryScheduleTimeOrderValidator.departure_follows_arrival(
      arrival,
      departure )

   assert follows is True


def Test_DepartureFollowsArrival_TestDepartureAfterArrival_ExpectTrue() -> None:
   arrival = TIME_10_00
   departure = TIME_17_00

   follows = ItineraryScheduleTimeOrderValidator.departure_follows_arrival(
      arrival,
      departure )

   assert follows is True


def Test_DepartureFollowsArrival_TestDepartureBeforeArrival_ExpectFalse() -> None:
   arrival = TIME_17_00
   departure = TIME_10_00

   follows = ItineraryScheduleTimeOrderValidator.departure_follows_arrival(
      arrival,
      departure )

   assert follows is False


def Test_DepartureFollowsArrival_TestSameTime_ExpectFalse() -> None:
   arrival = TIME_10_00
   departure = arrival

   follows = ItineraryScheduleTimeOrderValidator.departure_follows_arrival(
      arrival,
      departure )

   assert follows is False
