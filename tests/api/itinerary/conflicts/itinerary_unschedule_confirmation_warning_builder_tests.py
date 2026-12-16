from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.itinerary_unschedule_confirmation_warning_builder import ItineraryUnscheduleConfirmationWarningBuilder
from api.itinerary.conflicts.itinerary_unschedule_requirements import ItineraryUnscheduleRequirements
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType

TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )

ZEBRA_TALK = GuardiansTalkDiff(
   name=TestPlaces.animals.GREVYS_ZEBRA,
   is_deleted=False,
   start_time=TIME_12_00_PM,
   end_time=DateValues.display_time_string( time( 12, 30 ) ),
   location=TestPlaces.exhibits.AFRICA_SAVANNA,
)
RAINFOREST = WildEncounterDiff(
   name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
   is_deleted=False,
   start_time=TIME_12_00_PM,
   end_time=DateValues.display_time_string( time( 12, 45 ) ),
)


def Test_Build_TestPendingTalkAndEncounter_ExpectSaveResultWithReasons() -> None:
   requirements = ItineraryUnscheduleRequirements(
      talks=[ ZEBRA_TALK ],
      encounters=[ RAINFOREST ] )

   result = ItineraryUnscheduleConfirmationWarningBuilder.build(
      requirements,
      ItineraryBuilder.empty(),
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False )

   assert result is not None
   assert result.status == ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS
   assert [ reason.code for reason in result.reasons ] == [
      ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
      ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
   ]


def Test_Build_TestBothConfirmed_ExpectNone() -> None:
   requirements = ItineraryUnscheduleRequirements(
      talks=[ ZEBRA_TALK ],
      encounters=[ RAINFOREST ] )

   result = ItineraryUnscheduleConfirmationWarningBuilder.build(
      requirements,
      ItineraryBuilder.empty(),
      confirming_guardians_talk_unschedule=True,
      confirming_wild_encounter_unschedule=True )

   assert result is None


def Test_Build_TestEmptyRequirements_ExpectNone() -> None:
   requirements = ItineraryUnscheduleRequirements( talks=[], encounters=[] )

   result = ItineraryUnscheduleConfirmationWarningBuilder.build(
      requirements,
      ItineraryBuilder.empty(),
      confirming_guardians_talk_unschedule=False,
      confirming_wild_encounter_unschedule=False )

   assert result is None
