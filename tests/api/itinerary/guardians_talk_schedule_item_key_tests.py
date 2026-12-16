from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.schedule_item_key_separator import ScheduleItemKeySeparator
from api.shared.calendar_dates import DateValues

TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30 = DateValues.time_key_string( time( 10, 30 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )

GORILLA_TALK = 'Gorilla Guardians'


def Test_FromWire_TestStartTime_ExpectNormalizedKey() -> None:
   start_time = TIME_10_00
   wire = ScheduleItemKeySeparator.VALUE.join( [ GORILLA_TALK, start_time ] )
   normalized_start = DateValues.normalize_schedule_time( start_time )

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key == GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=normalized_start )
   assert key.to_wire() == ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, normalized_start ] )


def Test_FromWire_TestStartAndEndTime_ExpectNormalizedKey() -> None:
   start_time = TIME_10_00
   end_time = TIME_10_30
   wire = ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, start_time, end_time ] )
   normalized_start = DateValues.normalize_schedule_time( start_time )
   normalized_end = DateValues.normalize_schedule_time( end_time )

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key == GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=normalized_start,
      end_time=normalized_end )


def Test_FromWire_TestMissingTime_ExpectNone() -> None:
   wire = GORILLA_TALK

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEmptyTime_ExpectNone() -> None:
   wire = f'{ GORILLA_TALK }{ ScheduleItemKeySeparator.VALUE }'

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEnclosure_ExpectEnclosureKept() -> None:
   start_time = TIME_10_00
   end_time = TIME_10_30
   enclosure_name = TestPlaces.exhibits.GIRAFFE_HOUSE
   wire = ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, start_time, end_time, enclosure_name ] )
   normalized_start = DateValues.normalize_schedule_time( start_time )
   normalized_end = DateValues.normalize_schedule_time( end_time )

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key == GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=normalized_start,
      end_time=normalized_end,
      enclosure_name=enclosure_name )
   assert key.to_wire() == ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, normalized_start, normalized_end, enclosure_name ] )


def Test_FromWire_TestInvalidEnclosureEndTime_ExpectNone() -> None:
   start_time = TIME_10_00
   end_time = 'bad'
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   wire = ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, start_time, end_time, enclosure_name ] )

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestInvalidEndTime_ExpectNone() -> None:
   start_time = TIME_10_00
   end_time = 'bad'
   wire = ScheduleItemKeySeparator.VALUE.join(
      [ GORILLA_TALK, start_time, end_time ] )

   key = GuardiansTalkScheduleItemKey.from_wire( wire )

   assert key is None


def Test_FromWires_TestMixedEntries_ExpectValidKeysOnly() -> None:
   start_time = TIME_10_00
   other_name = 'Rhino Talk'
   other_start = DateValues.time_key_string( time( 11, 0 ) )
   wires = [
      ScheduleItemKeySeparator.VALUE.join( [ GORILLA_TALK, start_time ] ),
      '',
      other_name,
      ScheduleItemKeySeparator.VALUE.join( [ other_name, other_start ] ),
   ]

   keys = GuardiansTalkScheduleItemKey.from_wires( wires )

   assert keys == [
      GuardiansTalkScheduleItemKey(
         name=GORILLA_TALK,
         start_time=DateValues.normalize_schedule_time( start_time ) ),
      GuardiansTalkScheduleItemKey(
         name=other_name,
         start_time=DateValues.normalize_schedule_time( other_start ) ),
   ]


def Test_FromRow_TestGuardiansTalkRecord_ExpectScheduleItemKey() -> None:
   start_time = TIME_10_00
   end_time = TIME_10_30
   record = ItineraryGuardiansTalkRecord(
      talk_name=GORILLA_TALK,
      start_time=start_time,
      end_time=end_time,
      is_deleted=False )

   key = GuardiansTalkScheduleItemKey.from_row( record )

   assert key == GuardiansTalkScheduleItemKey(
      name=record.talk_name,
      start_time=DateValues.normalize_schedule_time( record.start_time ),
      end_time=DateValues.normalize_schedule_time( record.end_time ) )


def Test_Equality_TestEndTimeDifference_ExpectIgnored() -> None:
   start_time = TIME_10_00_AM
   start_only = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=start_time )
   with_end = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=start_time,
      end_time=TIME_10_30_AM )
   different_start = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=DateValues.display_time_string( time( 11, 0 ) ),
      end_time=TIME_10_30_AM )

   assert start_only == with_end
   assert hash( start_only ) == hash( with_end )
   assert start_only != different_start


def Test_PostInit_TestInvalidStartTime_ExpectValueError() -> None:
   start_time = 'not-a-time'

   with pytest.raises( ValueError, match='Invalid guardians talk start time' ):
      GuardiansTalkScheduleItemKey(
         name=GORILLA_TALK,
         start_time=start_time )


def Test_PostInit_TestInvalidEndTime_ExpectValueError() -> None:
   start_time = TIME_10_00_AM
   end_time = 'not-a-time'

   with pytest.raises( ValueError, match='Invalid guardians talk end time' ):
      GuardiansTalkScheduleItemKey(
         name=GORILLA_TALK,
         start_time=start_time,
         end_time=end_time )


def Test_FromRow_TestEnclosure_ExpectEnclosureKept() -> None:
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   record = ItineraryGuardiansTalkRecord(
      talk_name=GORILLA_TALK,
      start_time=TIME_10_00,
      end_time=TIME_10_30,
      is_deleted=False,
      enclosure_name=enclosure_name )

   key = GuardiansTalkScheduleItemKey.from_row( record )

   assert key.enclosure_name == record.enclosure_name


def Test_FromRow_TestRowWithoutEnclosure_ExpectEmptyEnclosure() -> None:
   record = ItineraryGuardiansTalkRecord(
      talk_name=GORILLA_TALK,
      start_time=TIME_10_00,
      end_time=TIME_10_30,
      is_deleted=False )

   key = GuardiansTalkScheduleItemKey.from_row( record )

   assert key.enclosure_name == record.enclosure_name


def Test_FromRow_TestInvalidProvidedEndTime_ExpectNone() -> None:
   row = {
      'name': GORILLA_TALK,
      'start_time': TIME_10_00,
      'end_time': 'bad',
   }

   key = GuardiansTalkScheduleItemKey.from_row( row )

   assert key is None


def Test_FromRow_TestMissingName_ExpectNone() -> None:
   row = {
      'start_time': TIME_10_00,
   }

   key = GuardiansTalkScheduleItemKey.from_row( row )

   assert key is None


def Test_Equality_TestNonKey_ExpectNotImplemented() -> None:
   key = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=TIME_10_00_AM )
   other = 'not-a-key'

   result = key.__eq__( other )

   assert result is NotImplemented


def Test_ToWire_TestEnclosureWithoutEndTime_ExpectBlankEndSlot() -> None:
   start_time = TIME_10_00_AM
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   key = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=start_time,
      enclosure_name=enclosure_name )

   wire = key.to_wire()

   assert wire == ScheduleItemKeySeparator.VALUE.join(
      [ key.name, key.start_time, '', key.enclosure_name ] )


def Test_ToWire_TestWithEndTime_ExpectEndIncluded() -> None:
   start_time = TIME_10_00_AM
   end_time = TIME_10_30_AM
   key = GuardiansTalkScheduleItemKey(
      name=GORILLA_TALK,
      start_time=start_time,
      end_time=end_time )

   wire = key.to_wire()

   assert wire == ScheduleItemKeySeparator.VALUE.join(
      [ key.name, key.start_time, key.end_time ] )
