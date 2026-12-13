from __future__ import annotations

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.itinerary.scheduling.unscheduling.guardians_talk_unschedule_preparer import GuardiansTalkUnschedulePreparer
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.calendar_dates import DateValues


ZEBRA_TALK = "Grevy's Zebra"
LION_TALK = 'African Lion'


def _empty_saved() -> SavedItinerary:
   return SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
   )


def Test_TimeBlocks_TestTimedTalk_ExpectTimeBlock() -> None:
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time='12:00 PM',
      end_time='12:30 PM' )

   result = GuardiansTalkUnschedulePreparer.time_blocks( [ talk ] )

   assert result == [
      TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( talk.start_time ),
         end_seconds=DateValues.time_value_in_seconds( talk.end_time ) ),
   ]


def Test_NewlyAddedActive_TestNewTimedTalk_ExpectTalk() -> None:
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time='12:00 PM',
      end_time='12:30 PM' )

   result = GuardiansTalkUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ talk ] )

   assert result == [ talk ]


def Test_NewlyAddedActive_TestAlreadySavedTalk_ExpectEmpty() -> None:
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time='12:00 PM',
      end_time='12:30 PM' )
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      guardians_talk_rows=[
         ItineraryGuardiansTalkRecord(
            talk_name=talk.name,
            start_time=talk.start_time,
            end_time=talk.end_time,
            is_deleted=False ),
      ],
   )

   result = GuardiansTalkUnschedulePreparer.newly_added_active( saved, [ talk ] )

   assert result == []


def Test_NewlyAddedActive_TestDeletedTalk_ExpectEmpty() -> None:
   talk = GuardiansTalkDiff(
      name=LION_TALK,
      is_deleted=True,
      start_time='1:00 PM',
      end_time='1:30 PM' )

   result = GuardiansTalkUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ talk ] )

   assert result == []


def Test_NewlyAddedActive_TestUntimedTalk_ExpectEmpty() -> None:
   talk = GuardiansTalkDiff(
      name='Slender-Tailed Meerkat',
      is_deleted=False,
      start_time=None,
      end_time=None )

   result = GuardiansTalkUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ talk ] )

   assert result == []


def Test_SavedItineraryHasOverlap_TestOverlappingAnimal_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      animal_rows=[
         ItineraryAnimalRecord(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=None,
            new_likelihood=100,
            start_time='12:00 PM',
            end_time='12:08 PM' ),
      ],
   )
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time='12:00 PM',
      end_time='12:30 PM' )

   result = GuardiansTalkUnschedulePreparer.saved_itinerary_has_overlap( saved, [ talk ] )

   assert result
