from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.app_string_provider import AppStringProvider
from api.restaurants.status.restaurant_status_builder import RestaurantStatusBuilder
from api.shared.date_values import DateValues


RESTAURANT_NAME = TestPlaces.restaurants.AFRICA_RESTAURANT
CLOSURE_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
CLOSURE_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
CUSTOM_CLOSED_MESSAGE = 'Closed for maintenance.'


def Test_BuildClosedSchedule_TestEmptyMessage_ExpectDefaultGuestStatusMessage() -> None:
   schedule = RestaurantStatusBuilder.build_closed_schedule(
      restaurant=RESTAURANT_NAME,
      start_date=CLOSURE_START_DATE,
      end_date=CLOSURE_END_DATE,
      message='' )

   assert schedule.restaurant == RESTAURANT_NAME
   assert schedule.message == AppStringProvider.format(
      'guestStatus.locations.temporarilyClosed',
      name=RESTAURANT_NAME )


def Test_BuildClosedSchedule_TestCustomMessage_ExpectMessageRetained() -> None:
   schedule = RestaurantStatusBuilder.build_closed_schedule(
      restaurant=RESTAURANT_NAME,
      start_date=CLOSURE_START_DATE,
      end_date=CLOSURE_END_DATE,
      message=CUSTOM_CLOSED_MESSAGE )

   assert schedule.message == CUSTOM_CLOSED_MESSAGE


def Test_BuildOpeningSchedule_TestWeekdayFlags_ExpectMappedSchedule() -> None:
   monday = True
   wednesday = True

   schedule = RestaurantStatusBuilder.build_opening_schedule(
      restaurant=RESTAURANT_NAME,
      start_date=CLOSURE_START_DATE,
      end_date=CLOSURE_END_DATE,
      monday=monday,
      tuesday=False,
      wednesday=wednesday,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      message=CUSTOM_CLOSED_MESSAGE )

   assert schedule.restaurant == RESTAURANT_NAME
   assert schedule.monday is monday
   assert schedule.wednesday is wednesday


def Test_BuildClosureOverride_TestCustomMessage_ExpectMappedOverride() -> None:
   override = RestaurantStatusBuilder.build_closure_override(
      restaurant=RESTAURANT_NAME,
      start_date=CLOSURE_START_DATE,
      end_date=CLOSURE_END_DATE,
      message=CUSTOM_CLOSED_MESSAGE )

   assert override.restaurant == RESTAURANT_NAME
   assert override.is_closed is True
   assert override.message == CUSTOM_CLOSED_MESSAGE
