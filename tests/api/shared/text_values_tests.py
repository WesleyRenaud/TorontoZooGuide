from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.shared.text_values import TextValues

POLAR_BEAR = 'polar bear'

def Test_NormalizeForMatching_TestMixedCaseAndWhitespace_ExpectLowercaseTrimmed() -> None:
   name = TestPlaces.animals.AFRICAN_LION
   value = f'  { name }  '

   normalized = TextValues.normalize_for_matching( value )

   assert normalized == name.lower()


def Test_NormalizeForMatching_TestNone_ExpectEmptyString() -> None:
   value = None

   normalized = TextValues.normalize_for_matching( value )

   assert normalized == ''


def Test_Spaced_TestKey_ExpectSpacesAroundKey() -> None:
   assert TextValues.spaced( POLAR_BEAR ) == ' polar bear '


def Test_Plural_TestKey_ExpectTrailingS() -> None:
   assert TextValues.plural( POLAR_BEAR ) == 'polar bears'


def Test_Beside_TestTwoStrings_ExpectSpaceBetween() -> None:
   assert TextValues.beside( POLAR_BEAR, 'pool' ) == 'polar bear pool'


def Test_JoinLines_TestLines_ExpectNewlineBetween() -> None:
   lines = [ POLAR_BEAR, 'pool' ]

   joined = TextValues.join_lines( lines )

   assert joined == 'polar bear\npool'


def Test_JoinParagraphs_TestParagraphs_ExpectBlankLineBetween() -> None:
   paragraphs = [ POLAR_BEAR, 'pool' ]

   joined = TextValues.join_paragraphs( paragraphs )

   assert joined == 'polar bear\n\npool'


def Test_JoinComma_TestValues_ExpectCommaAndSpaceBetween() -> None:
   values = [ POLAR_BEAR, 'pool' ]

   joined = TextValues.join_comma( values )

   assert joined == 'polar bear, pool'
