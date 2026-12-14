from __future__ import annotations

from api.guardians.itinerary.itinerary_guardians_talks_builder import ItineraryGuardiansTalksBuilder
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.models.guardians_talk import GuardiansTalk
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

TIME_10_00_AM = '10:00 AM'
TIME_10_20_AM = '10:20 AM'
TIME_1_00_PM = '1:00 PM'
TIME_2_00_PM = '2:00 PM'

LION_TALK = 'Lion Talk'
ZEBRA_TALK = 'Zebra Talk'
SAVED_START = '11:00 AM'
SAVED_END = DateValues.add_minutes_to_time( SAVED_START, 30 )


def _guardians_talk(
      name: str,
      *,
      start_time: str | None = None,
      end_time: str | None = None,
      is_deleted: bool = False ) -> GuardiansTalk:
   return GuardiansTalk(
      name=name,
      location='Talk Circle',
      x_coord=1.0,
      y_coord=2.0,
      start_time=start_time,
      end_time=end_time,
      is_deleted=is_deleted )


def _saved_guardians_talk(
      *,
      talk_name: str,
      start_time: str | None = None,
      end_time: str | None = None,
      is_deleted: bool = False,
      location: str = '' ) -> ItineraryGuardiansTalkRecord:
   return ItineraryGuardiansTalkRecord(
      talk_name=talk_name,
      start_time=start_time,
      end_time=end_time,
      is_deleted=is_deleted,
      location=location )


def Test_Build_TestMatchingSaved_ExpectTimesAndDeletedCopied() -> None:
   talks = [ _guardians_talk( LION_TALK ) ]
   saved = [
      _saved_guardians_talk(
         talk_name=LION_TALK,
         start_time=SAVED_START,
         end_time=SAVED_END,
         is_deleted=True ),
   ]

   result = ItineraryGuardiansTalksBuilder.build( talks, saved )

   assert result[ Position.FIRST ].start_time == SAVED_START
   assert result[ Position.FIRST ].end_time == SAVED_END
   assert result[ Position.FIRST ].is_deleted is True


def Test_Build_TestMatchingLocation_ExpectTimesCopied() -> None:
   talk = _guardians_talk( LION_TALK )
   saved = [
      _saved_guardians_talk(
         talk_name=LION_TALK,
         start_time=SAVED_START,
         end_time=SAVED_END,
         location=talk.location ),
   ]

   result = ItineraryGuardiansTalksBuilder.build( [ talk ], saved )

   assert result[ Position.FIRST ].start_time == SAVED_START
   assert result[ Position.FIRST ].end_time == SAVED_END
   assert result[ Position.FIRST ].location == talk.location


def Test_Build_TestNoMatch_ExpectUnchanged() -> None:
   talks = [
      _guardians_talk(
         ZEBRA_TALK,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_20_AM,
         is_deleted=False ),
   ]
   saved = [
      _saved_guardians_talk(
         talk_name=LION_TALK,
         start_time=SAVED_START,
         end_time=SAVED_END,
         is_deleted=True ),
   ]

   result = ItineraryGuardiansTalksBuilder.build( talks, saved )

   assert result[ Position.FIRST ].name == ZEBRA_TALK
   assert result[ Position.FIRST ].start_time == TIME_10_00_AM
   assert result[ Position.FIRST ].end_time == TIME_10_20_AM
   assert result[ Position.FIRST ].is_deleted is False


def Test_Build_TestSortsByNameAndStartTime_ExpectOrdered() -> None:
   talks = [
      _guardians_talk( ZEBRA_TALK, start_time=TIME_2_00_PM ),
      _guardians_talk( LION_TALK, start_time=TIME_1_00_PM ),
      _guardians_talk( LION_TALK, start_time=SAVED_START ),
   ]

   result = ItineraryGuardiansTalksBuilder.build( talks, [] )

   assert [ ( talk.name, talk.start_time ) for talk in result ] == [
      ( LION_TALK, SAVED_START ),
      ( LION_TALK, TIME_1_00_PM ),
      ( ZEBRA_TALK, TIME_2_00_PM ),
   ]
