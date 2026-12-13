from __future__ import annotations

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.itinerary.scheduling.unscheduling.wild_encounter_unschedule_preparer import WildEncounterUnschedulePreparer
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.calendar_dates import DateValues

DATE_2026_06_15 = '2026-06-15'
TIME_2_00_PM = '2:00 PM'
TIME_2_45_PM = '2:45 PM'
TIME_5_00_PM = '5:00 PM'
TIME_9_30_AM = '9:30 AM'

RAINFOREST = 'African Rainforest'
KANGAROO = 'Kangaroo'


def _empty_saved() -> SavedItinerary:
   return SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
   )


def Test_TimeBlocks_TestTimedEncounter_ExpectTimeBlock() -> None:
   encounter = WildEncounterDiff(
      name=RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM )

   result = WildEncounterUnschedulePreparer.time_blocks( [ encounter ] )

   assert result == [
      TimeBlock(
         start_seconds=DateValues.time_value_in_seconds( encounter.start_time ),
         end_seconds=DateValues.time_value_in_seconds( encounter.end_time ) ),
   ]


def Test_NewlyAddedActive_TestNewTimedEncounter_ExpectEncounter() -> None:
   encounter = WildEncounterDiff(
      name=RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM )

   result = WildEncounterUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ encounter ] )

   assert result == [ encounter ]


def Test_NewlyAddedActive_TestAlreadySavedEncounter_ExpectEmpty() -> None:
   encounter = WildEncounterDiff(
      name=RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM )
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      wild_encounter_rows=[
         ItineraryWildEncounterRecord(
            wild_encounter=encounter.name,
            start_time=encounter.start_time,
            end_time=encounter.end_time,
            is_deleted=False ),
      ],
   )

   result = WildEncounterUnschedulePreparer.newly_added_active(
      saved,
      [ encounter ] )

   assert result == []


def Test_NewlyAddedActive_TestDeletedEncounter_ExpectEmpty() -> None:
   encounter = WildEncounterDiff(
      name=KANGAROO,
      is_deleted=True,
      start_time='1:00 PM',
      end_time='1:45 PM' )

   result = WildEncounterUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ encounter ] )

   assert result == []


def Test_NewlyAddedActive_TestUntimedEncounter_ExpectEmpty() -> None:
   encounter = WildEncounterDiff(
      name='Guardians of White Rhinos',
      is_deleted=False,
      start_time=None,
      end_time=None )

   result = WildEncounterUnschedulePreparer.newly_added_active(
      _empty_saved(),
      [ encounter ] )

   assert result == []


def Test_SavedItineraryHasOverlap_TestOverlappingAnimal_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_2_00_PM,
            end_time='2:08 PM' ),
      ],
   )
   encounter = WildEncounterDiff(
      name=RAINFOREST,
      is_deleted=False,
      start_time=TIME_2_00_PM,
      end_time=TIME_2_45_PM )

   result = WildEncounterUnschedulePreparer.saved_itinerary_has_overlap(
      saved,
      [ encounter ] )

   assert result
