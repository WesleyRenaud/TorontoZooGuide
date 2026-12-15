from __future__ import annotations

from datetime import date
from datetime import time

import pytest

from api.itinerary.validation.itinerary_arrival_time_validator import ItineraryArrivalTimeValidator
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord

TIME_00_15 = DateValues.time_key_string( time( 0, 15 ) )
TIME_08_45 = DateValues.time_key_string( time( 8, 45 ) )
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_17_00 = DateValues.time_key_string( time( 17, 0 ) )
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


def Test_EarliestArrivalTime_TestEarlyAdmissionOffered_ExpectEarlyAdmission() -> None:
   zoo_hours = EARLY_ADMISSION_ZOO_HOURS

   earliest = ItineraryArrivalTimeValidator.earliest_arrival_time( zoo_hours )

   assert earliest == zoo_hours.early_admission_time


def Test_EarliestArrivalTime_TestStandardHours_ExpectOpenTime() -> None:
   zoo_hours = ZOO_HOURS

   earliest = ItineraryArrivalTimeValidator.earliest_arrival_time( zoo_hours )

   assert earliest == zoo_hours.open_time


def Test_EarliestAllowedArrivalMinutes_TestFixedZooStartTimes_ExpectEarliestStart() -> None:
   zoo_hours = ZOO_HOURS
   fixed_start = DateValues.display_time_string( time( 9, 0 ) )

   earliest_minutes = ItineraryArrivalTimeValidator.earliest_allowed_arrival_minutes(
      zoo_hours,
      [ fixed_start ] )

   assert earliest_minutes == DateValues.time_value_in_minutes( fixed_start )


def Test_EarliestAllowedArrivalMinutes_TestInvalidFixedStart_ExpectSkipped(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoo_hours = ZOO_HOURS
   invalid_start_time = 'not-a-time'
   original_time_value_in_minutes = DateValues.time_value_in_minutes

   def time_value_in_minutes( value: str ) -> int | None:
      if value == invalid_start_time:
         return None

      return original_time_value_in_minutes( value )

   monkeypatch.setattr(
      'api.itinerary.validation.itinerary_arrival_time_validator.DateValues.time_value_in_minutes',
      time_value_in_minutes )

   earliest_minutes = ItineraryArrivalTimeValidator.earliest_allowed_arrival_minutes(
      zoo_hours,
      [ invalid_start_time ] )

   assert earliest_minutes == original_time_value_in_minutes( zoo_hours.open_time )


def Test_ValidateForZooHours_TestBeforeOpen_ExpectOutOfBounds() -> None:
   minutes_before_open = DateValues.time_value_in_minutes( DateValues.time_key_string( time( 0, 30 ) ) )
   arrival_time = DateValues.subtract_minutes_from_time(
      ZOO_HOURS.open_time,
      minutes_before_open )
   departure_time = TIME_17_00

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestEqualsDeparture_ExpectOrderInvalid() -> None:
   departure_time = TIME_17_00
   arrival_time = departure_time

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_ORDER_INVALID


def Test_ValidateForZooHours_TestWithinHours_ExpectSuccess() -> None:
   arrival_time = TIME_10_00
   departure_time = TIME_17_00

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestNoDeparture_ExpectSuccess() -> None:
   arrival_time = TIME_10_00
   departure_time = None

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestAfterLastAdmission_ExpectOutOfBounds() -> None:
   minutes_after_last_admission = DateValues.time_value_in_minutes( TIME_00_15 )
   arrival_time = DateValues.add_minutes_to_time(
      ZOO_HOURS.last_admission_time,
      minutes_after_last_admission )
   departure_time = ZOO_HOURS.close_time

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestEarlyAdmissionArrival_ExpectSuccess() -> None:
   arrival_time = EARLY_ADMISSION_ZOO_HOURS.early_admission_time
   departure_time = TIME_17_00

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      EARLY_ADMISSION_ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.SUCCESS


def Test_ValidateForZooHours_TestBeforeEarlyAdmission_ExpectOutOfBounds() -> None:
   minutes_before_early_admission = DateValues.time_value_in_minutes( TIME_00_15 )
   arrival_time = DateValues.subtract_minutes_from_time(
      EARLY_ADMISSION_ZOO_HOURS.early_admission_time,
      minutes_before_early_admission )
   departure_time = TIME_17_00

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      EARLY_ADMISSION_ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestArrivalAfterDeparture_ExpectOrderInvalid() -> None:
   departure_time = TIME_17_00
   minutes_after_departure = DateValues.time_value_in_minutes( TIME_00_15 )
   arrival_time = DateValues.add_minutes_to_time(
      departure_time,
      minutes_after_departure )

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_ORDER_INVALID


def Test_ValidateForZooHours_TestBeforeOpenWithoutFixedStart_ExpectOutOfBounds() -> None:
   arrival_time = TIME_08_45
   departure_time = TIME_17_00

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time )

   assert error_type == ItineraryErrorType.TIME_OUT_OF_BOUNDS


def Test_ValidateForZooHours_TestFixedZooStartBeforeOpen_ExpectSuccess() -> None:
   arrival_time = TIME_08_45
   departure_time = TIME_17_00
   fixed_zoo_start_times = ( arrival_time, )

   error_type = ItineraryArrivalTimeValidator.validate_for_zoo_hours(
      arrival_time,
      ZOO_HOURS,
      departure_time=departure_time,
      fixed_zoo_start_times=fixed_zoo_start_times )

   assert error_type == ItineraryErrorType.SUCCESS
