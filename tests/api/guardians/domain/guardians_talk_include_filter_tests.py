from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.guardians.domain.guardians_talk_include_filter import GuardiansTalkIncludeFilter

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION

def Test_FromOptionalList_TestNone_ExpectAllTalksAllowed() -> None:
   talk_name = AFRICAN_LION

   include_filter = GuardiansTalkIncludeFilter.from_optional_list( None )

   assert include_filter.provisioned_explicitly is False
   assert include_filter.allows_talk_name( talk_name ) is True


def Test_ShouldReturnEmpty_TestExplicitEmptyList_ExpectTrue() -> None:
   include_filter = GuardiansTalkIncludeFilter.from_optional_list( [] )

   should_return_empty = include_filter.should_return_empty()

   assert should_return_empty is True


def Test_AllowsTalkName_TestIncludedName_ExpectTrue() -> None:
   talk_name = AFRICAN_LION
   include_filter = GuardiansTalkIncludeFilter.from_optional_list( [ f' { talk_name } ' ] )

   allowed = include_filter.allows_talk_name( talk_name.lower() )

   assert allowed is True


def Test_AllowsTalkName_TestExcludedName_ExpectFalse() -> None:
   talk_name = AFRICAN_LION
   other_name = TestPlaces.animals.MASAI_GIRAFFE
   include_filter = GuardiansTalkIncludeFilter.from_optional_list( [ talk_name ] )

   allowed = include_filter.allows_talk_name( other_name )

   assert allowed is False
