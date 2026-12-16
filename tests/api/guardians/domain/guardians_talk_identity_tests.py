from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.guardians.domain.guardians_talk_identity import GuardiansTalkIdentity
from api.itinerary.schedule_item_key_separator import ScheduleItemKeySeparator

AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
GIRAFFE_HOUSE = TestPlaces.exhibits.GIRAFFE_HOUSE
MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE

def Test_EnclosureName_TestNamedEnclosure_ExpectStrippedName() -> None:
   enclosure_name = ' Giraffe House '

   result = GuardiansTalkIdentity.enclosure_name( enclosure_name )

   assert result == enclosure_name.strip()


def Test_ItemKey_TestNamedEnclosure_ExpectNameAndEnclosureJoined() -> None:
   name = MASAI_GIRAFFE
   enclosure_name = GIRAFFE_HOUSE

   item_key = GuardiansTalkIdentity.item_key( name, enclosure_name )

   assert item_key == ScheduleItemKeySeparator.VALUE.join( [ name, enclosure_name ] )


def Test_ParseItemKey_TestNamedEnclosure_ExpectNameAndEnclosure() -> None:
   name = MASAI_GIRAFFE
   enclosure_name = GIRAFFE_HOUSE
   item_key = GuardiansTalkIdentity.item_key( name, enclosure_name )

   parsed_name, parsed_enclosure_name = GuardiansTalkIdentity.parse_item_key( item_key )

   assert parsed_name == name
   assert parsed_enclosure_name == enclosure_name


def Test_Matches_TestSameTalk_ExpectTrue() -> None:
   talk_name = MASAI_GIRAFFE
   location = AFRICAN_RAINFOREST_PAVILION
   enclosure_name = GIRAFFE_HOUSE

   matches = GuardiansTalkIdentity.matches(
      talk_name,
      location,
      enclosure_name,
      other_talk_name=talk_name,
      other_location=location,
      other_enclosure_name=enclosure_name,
   )

   assert matches is True


def Test_Matches_TestDifferentEnclosure_ExpectFalse() -> None:
   matches = GuardiansTalkIdentity.matches(
      MASAI_GIRAFFE,
      AFRICAN_RAINFOREST_PAVILION,
      GIRAFFE_HOUSE,
      other_talk_name=MASAI_GIRAFFE,
      other_location=AFRICAN_RAINFOREST_PAVILION,
      other_enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )

   assert matches is False
