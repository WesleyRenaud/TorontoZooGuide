from __future__ import annotations

from datetime import date
from datetime import time

from api.itinerary.validation.itinerary_departure_time_validator import ItineraryDepartureTimeValidator
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord

TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_18_00 = DateValues.time_key_string( time( 18, 0 ) )
TIME_19_00 = DateValues.time_key_string( time( 19, 0 ) )

ZOO_HOURS = ZooHoursRecord(
   operating_date=DateValues.date_key_string( date( 2026, 6, 15 ) ),
   early_admission_time=None,
   open_time=TIME_09_30,
   last_admission_time=TIME_18_00,
   close_time=TIME_19_00,
)

EARLY_ADMISSION_ZOO_HOURS = ZooHoursRecord(
   operating_date=DateValues.date_key_string( date( 2026, 6, 20 ) ),
   early_admission_time=DateValues.time_key_string( time( 9, 0 ) ),
   open_time=TIME_09_30,
   last_admission_time=TIME_18_00,
   close_time=TIME_19_00,
)

JUNE_22_ZOO_HOURS = ZooHoursRecord(
   operating_date=DateValues.date_key_string( date( 2026, 6, 22 ) ),
   early_admission_time=None,
   open_time=TIME_09_30,
   last_admission_time=DateValues.time_key_string( time( 17, 0 ) ),
   close_time=TIME_18_00,
)


def Test_ValidateForZooHours_TestBeforeOpen_ExpectOutOfBounds() -> None:
   minutes_before_open = DateValues.time_value_in_minutes( DateValues.time_key_string( time( 0, 30 ) ) )
   departure_time = DateValues.subtract_minutes_from_time(
      ZOO_HOURS.open_time,
      minutes_before_open )
   arrival_time = ZOO_HOURS.open_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestEqualsArrival_ExpectOrderInvalid() -> None:
   arrival_time = ZOO_HOURS.open_time
   departure_time = arrival_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.TIME_ORDER_INVALID


def Test_ValidateForZooHours_TestWithinHours_ExpectSuccess() -> None:
   departure_time = ZOO_HOURS.last_admission_time
   arrival_time = ZOO_HOURS.open_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestNoArrival_ExpectSuccess() -> None:
   departure_time = ZOO_HOURS.last_admission_time
   arrival_time = None

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestEarlyAdmissionWindow_ExpectSuccess() -> None:
   minutes_after_early_admission = DateValues.time_value_in_minutes( DateValues.time_key_string( time( 0, 8 ) ) )
   departure_time = DateValues.add_minutes_to_time(
      EARLY_ADMISSION_ZOO_HOURS.early_admission_time,
      minutes_after_early_admission )
   arrival_time = EARLY_ADMISSION_ZOO_HOURS.early_admission_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      EARLY_ADMISSION_ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestBeforeEarlyAdmission_ExpectOutOfBounds() -> None:
   minutes_before_early_admission = DateValues.time_value_in_minutes( DateValues.time_key_string( time( 0, 1 ) ) )
   departure_time = DateValues.subtract_minutes_from_time(
      EARLY_ADMISSION_ZOO_HOURS.early_admission_time,
      minutes_before_early_admission )
   arrival_time = EARLY_ADMISSION_ZOO_HOURS.early_admission_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      EARLY_ADMISSION_ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestAfterClose_ExpectOutOfBounds() -> None:
   minutes_after_close = DateValues.time_value_in_minutes( DateValues.time_key_string( time( 0, 15 ) ) )
   departure_time = DateValues.add_minutes_to_time(
      ZOO_HOURS.close_time,
      minutes_after_close )
   arrival_time = ZOO_HOURS.open_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestAfterShorterDayClose_ExpectOutOfBounds() -> None:
   departure_time = ZOO_HOURS.close_time
   arrival_time = JUNE_22_ZOO_HOURS.open_time

   error_type = ItineraryDepartureTimeValidator.validate_for_zoo_hours(
      departure_time,
      JUNE_22_ZOO_HOURS,
      arrival_time=arrival_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS
