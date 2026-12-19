from __future__ import annotations

from tools.lint.python_fixture_literal_kind import PythonFixtureLiteralKind

PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
DISPLAY_CLOCK = ' '.join( [ '9:30', 'AM' ] )
ANIMAL_NAME = ' '.join( [ 'Giant', 'Panda' ] )


def Test_FixtureLiteralKind_TestClock_ExpectClock() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( ':'.join( [ '9', '30' ] ) ) == 'clock'


def Test_FixtureLiteralKind_TestDisplayClock_ExpectClock() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( DISPLAY_CLOCK ) == 'clock'


def Test_FixtureLiteralKind_TestDate_ExpectDate() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( '-'.join( [ '2026', '06', '15' ] ) ) == 'date'


def Test_FixtureLiteralKind_TestPhrase_ExpectPhrase() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( PHRASE ) == 'phrase'


def Test_FixtureLiteralKind_TestSql_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( 'select name from animals' ) == None


def Test_FixtureLiteralKind_TestMultiline_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( 'first line\nsecond line' ) == None


def Test_FixtureLiteralKind_TestSingleWord_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( 'word' ) == None


def Test_FixtureLiteralKind_TestShortWords_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( 'a b' ) == None


def Test_FixtureLiteralKind_TestNoLetters_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( '!! !!' ) == None


def Test_FixtureLiteralKind_TestDigitsOnlyPhrase_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( '12 34' ) == None


def Test_FixtureLiteralKind_TestTypeExpression_ExpectNone() -> None:
   assert PythonFixtureLiteralKind.fixture_literal_kind( 'Mapping[ str, object ]' ) == None


def Test_IsTypeExpression_TestGenericType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( 'dict[ str, object ]' )


def Test_IsTypeExpression_TestUnionType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( 'int | str' )


def Test_IsTypeExpression_TestAttributeType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( 'tuple[ datetime.date, datetime.date ]' )


def Test_IsTypeExpression_TestVariadicTupleType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( 'tuple[ int, ... ]' )


def Test_IsTypeExpression_TestLiteralType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( "Literal[ 'a', 1, True, None ]" )


def Test_IsTypeExpression_TestListType_ExpectTrue() -> None:
   assert PythonFixtureLiteralKind.is_type_expression( 'list[ str ]' )


def Test_IsTypeExpression_TestFixturePhrase_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( ANIMAL_NAME )


def Test_IsTypeExpression_TestPhraseWithOperatorWord_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'not found' )


def Test_IsTypeExpression_TestInvalidSyntax_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'dict[ str' )


def Test_IsTypeExpression_TestPlainConstant_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( "'text'" )


def Test_IsTypeExpression_TestCall_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'list( items )' )


def Test_IsTypeExpression_TestArithmeticOperator_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'int + str' )


def Test_IsTypeExpression_TestFloatConstant_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'Literal[ 1.5 ]' )


def Test_IsTypeExpression_TestSubscriptCall_ExpectFalse() -> None:
   assert not PythonFixtureLiteralKind.is_type_expression( 'items[ index() ]' )
