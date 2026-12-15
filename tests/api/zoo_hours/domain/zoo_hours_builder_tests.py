from __future__ import annotations

from datetime import date
from datetime import time

from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord
from api.zoo_hours.domain.zoo_hours_builder import ZooHoursBuilder

DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
DATE_2026_06_22 = DateValues.date_key_string( date( 2026, 6, 22 ) )
DATE_2026_12_25 = DateValues.date_key_string( date( 2026, 12, 25 ) )
TIME_09_00 = DateValues.time_key_string( time( 9, 0 ) )
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_15_00 = DateValues.time_key_string( time( 15, 0 ) )
TIME_16_00 = DateValues.time_key_string( time( 16, 0 ) )
TIME_17_00 = DateValues.time_key_string( time( 17, 0 ) )
TIME_18_00 = DateValues.time_key_string( time( 18, 0 ) )
TIME_19_00 = DateValues.time_key_string( time( 19, 0 ) )

JUNE_20_RECORD = ZooHoursRecord(
   operating_date=DATE_2026_06_20,
   early_admission_time=TIME_09_00,
   open_time=TIME_09_30,
   last_admission_time=TIME_18_00,
   close_time=TIME_19_00 )

JUNE_22_RECORD = ZooHoursRecord(
   operating_date=DATE_2026_06_22,
   early_admission_time=None,
   open_time=TIME_09_30,
   last_admission_time=TIME_17_00,
   close_time=TIME_18_00 )

DECEMBER_25_RECORD = ZooHoursRecord(
   operating_date=DATE_2026_12_25,
   early_admission_time=None,
   open_time=TIME_11_00,
   last_admission_time=TIME_15_00,
   close_time=TIME_16_00 )


def Test_Build_TestZooHoursRecord_ExpectMapsOperatingHours() -> None:
   record = ZooHoursRecord(
      operating_date=DATE_2026_06_20,
      early_admission_time=TIME_09_00,
      open_time=TIME_09_30,
      last_admission_time=TIME_18_00,
      close_time=TIME_19_00 )

   hours = ZooHoursBuilder.build( record )

   assert hours.date == DATE_2026_06_20
   assert hours.early_admission_time == TIME_09_00
   assert hours.open_time == TIME_09_30
   assert hours.last_admission_time == TIME_18_00
   assert hours.close_time == TIME_19_00


def Test_Build_TestSeededOperatingDates_ExpectToDict() -> None:
   result = ZooHoursBuilder.build( JUNE_20_RECORD ).to_dict()

   assert result == {
      'date': DATE_2026_06_20,
      'earlyAdmissionTime': TIME_09_00,
      'openTime': TIME_09_30,
      'lastAdmissionTime': TIME_18_00,
      'closeTime': TIME_19_00,
   }
   result = ZooHoursBuilder.build( JUNE_22_RECORD ).to_dict()

   assert result == {
      'date': DATE_2026_06_22,
      'earlyAdmissionTime': None,
      'openTime': TIME_09_30,
      'lastAdmissionTime': TIME_17_00,
      'closeTime': TIME_18_00,
   }
   result = ZooHoursBuilder.build( DECEMBER_25_RECORD ).to_dict()

   assert result == {
      'date': DATE_2026_12_25,
      'earlyAdmissionTime': None,
      'openTime': TIME_11_00,
      'lastAdmissionTime': TIME_15_00,
      'closeTime': TIME_16_00,
   }
