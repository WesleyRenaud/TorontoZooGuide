from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.restaurants.scheduling.restaurant_opening_schedule import RestaurantOpeningSchedule
from api.restaurants.scheduling.restaurant_schedule_override import RestaurantScheduleOverride
from api.shared.amenity_coordinator_mutations import AmenityCoordinatorMutations
from api.shared.date_values import DateValues
from api.shared.enums.position import Position


AMENITY_NAME = TestPlaces.restaurants.AFRICA_RESTAURANT
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Closed for testing.'


def _mutations(
      *,
      saved_schedules: list[ RestaurantOpeningSchedule ],
      saved_overrides: list[ RestaurantScheduleOverride ],
      replaced: list[ RestaurantOpeningSchedule ],
      trimmed: list[ RestaurantOpeningSchedule ],
) -> AmenityCoordinatorMutations[ RestaurantOpeningSchedule, RestaurantScheduleOverride ]:
   return AmenityCoordinatorMutations(
      build_closed_schedule=lambda name, start_date, end_date, message: RestaurantOpeningSchedule(
         restaurant=name,
         start_date=start_date,
         end_date=end_date,
         monday=False,
         tuesday=False,
         wednesday=False,
         thursday=False,
         friday=False,
         saturday=False,
         sunday=False,
         holidays_only=False,
         message=message ),
      build_opening_schedule=lambda name, start_date, end_date, monday, tuesday, wednesday, thursday, friday, saturday, sunday, holidays_only, message: RestaurantOpeningSchedule(
         restaurant=name,
         start_date=start_date,
         end_date=end_date,
         monday=monday,
         tuesday=tuesday,
         wednesday=wednesday,
         thursday=thursday,
         friday=friday,
         saturday=saturday,
         sunday=sunday,
         holidays_only=holidays_only,
         message=message ),
      build_closure_override=lambda name, start_date, end_date, message: RestaurantScheduleOverride(
         restaurant=name,
         start_date=start_date,
         end_date=end_date,
         is_closed=True,
         message=message ),
      save_opening_schedule=lambda _conn, schedule: saved_schedules.append( schedule ) or True,
      save_schedule_override=lambda _conn, override: saved_overrides.append( override ) or True,
      save_replacing_overlaps=lambda _conn, schedule: replaced.append( schedule ) or True,
      save_trimming_overlaps=lambda _conn, schedule: trimmed.append( schedule ) or True )


def Test_SetOpeningSchedule_TestPayload_ExpectBuiltScheduleSaved(
      stub_request_connection: None,
) -> None:
   monday = True
   saved_schedules: list[ RestaurantOpeningSchedule ] = []
   mutations = _mutations(
      saved_schedules=saved_schedules,
      saved_overrides=[],
      replaced=[],
      trimmed=[] )

   saved = mutations.set_opening_schedule(
      AMENITY_NAME,
      START_DATE,
      END_DATE,
      monday=monday,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      message=MESSAGE )

   assert saved is True
   assert saved_schedules[ Position.FIRST ].monday is monday


def Test_SetAsClosed_TestPayload_ExpectBuiltScheduleSaved(
      stub_request_connection: None,
) -> None:
   saved_schedules: list[ RestaurantOpeningSchedule ] = []
   mutations = _mutations(
      saved_schedules=saved_schedules,
      saved_overrides=[],
      replaced=[],
      trimmed=[] )

   saved = mutations.set_as_closed( AMENITY_NAME, START_DATE, END_DATE, MESSAGE )

   assert saved is True
   assert saved_schedules[ Position.FIRST ].restaurant == AMENITY_NAME
   assert saved_schedules[ Position.FIRST ].message == MESSAGE


def Test_SetClosureOverride_TestPayload_ExpectOverrideSaved(
      stub_request_connection: None,
) -> None:
   saved_overrides: list[ RestaurantScheduleOverride ] = []
   mutations = _mutations(
      saved_schedules=[],
      saved_overrides=saved_overrides,
      replaced=[],
      trimmed=[] )

   saved = mutations.set_closure_override( AMENITY_NAME, START_DATE, END_DATE, MESSAGE )

   assert saved is True
   assert saved_overrides[ Position.FIRST ].restaurant == AMENITY_NAME


def Test_ReplaceOpeningScheduleOverlaps_TestPayload_ExpectReplacePath(
      stub_request_connection: None,
) -> None:
   monday = True
   replaced: list[ RestaurantOpeningSchedule ] = []
   mutations = _mutations(
      saved_schedules=[],
      saved_overrides=[],
      replaced=replaced,
      trimmed=[] )

   saved = mutations.replace_opening_schedule_overlaps(
      AMENITY_NAME,
      START_DATE,
      END_DATE,
      monday=monday,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      message=MESSAGE )

   assert saved is True
   assert replaced[ Position.FIRST ].monday is monday


def Test_TrimOpeningScheduleOverlaps_TestPayload_ExpectTrimPath(
      stub_request_connection: None,
) -> None:
   tuesday = True
   trimmed: list[ RestaurantOpeningSchedule ] = []
   mutations = _mutations(
      saved_schedules=[],
      saved_overrides=[],
      replaced=[],
      trimmed=trimmed )

   saved = mutations.trim_opening_schedule_overlaps(
      AMENITY_NAME,
      START_DATE,
      END_DATE,
      monday=False,
      tuesday=tuesday,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      message=MESSAGE )

   assert saved is True
   assert trimmed[ Position.FIRST ].tuesday is tuesday
