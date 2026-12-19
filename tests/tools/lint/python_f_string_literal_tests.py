from __future__ import annotations

from tools.lint.python_f_string_literal import PythonFStringLiteral


def Test_IsFStringToken_TestLowercasePrefix_ExpectTrue() -> None:
   assert PythonFStringLiteral.is_f_string_token( 'f"a"' )


def Test_IsFStringToken_TestUppercaseCombinedPrefix_ExpectTrue() -> None:
   assert PythonFStringLiteral.is_f_string_token( "RF'a'" )


def Test_IsFStringToken_TestRawPrefix_ExpectFalse() -> None:
   assert not PythonFStringLiteral.is_f_string_token( 'r"a"' )


def Test_IsFStringToken_TestNoPrefix_ExpectFalse() -> None:
   assert not PythonFStringLiteral.is_f_string_token( '"a"' )


def Test_StartsEscapedBrace_TestDoubledBrace_ExpectTrue() -> None:
   assert PythonFStringLiteral.starts_escaped_brace( '{{}}', 0 )


def Test_StartsEscapedBrace_TestSingleBrace_ExpectFalse() -> None:
   assert not PythonFStringLiteral.starts_escaped_brace( '{a}', 0 )


def Test_StartsEscapedBrace_TestBraceAtEnd_ExpectFalse() -> None:
   assert not PythonFStringLiteral.starts_escaped_brace( 'a{', 1 )


def Test_SkipStringLiteral_TestSingleQuoted_ExpectIndexAfterClosingQuote() -> None:
   assert PythonFStringLiteral.skip_string_literal( "'ab' + c", 0 ) == 4


def Test_SkipStringLiteral_TestEscapedQuote_ExpectIndexAfterClosingQuote() -> None:
   assert PythonFStringLiteral.skip_string_literal( r'"a\"b" c', 0 ) == 6


def Test_SkipStringLiteral_TestUnterminatedSingleQuoted_ExpectEndOfText() -> None:
   assert PythonFStringLiteral.skip_string_literal( "'abc", 0 ) == 4


def Test_SkipStringLiteral_TestTripleQuoted_ExpectIndexAfterClosingQuotes() -> None:
   assert PythonFStringLiteral.skip_string_literal( "'''a'b''' c", 0 ) == 9


def Test_SkipStringLiteral_TestEscapedTripleQuote_ExpectIndexAfterClosingQuotes() -> None:
   assert PythonFStringLiteral.skip_string_literal( r'"""a\"""b""" c', 0 ) == 12


def Test_SkipStringLiteral_TestUnterminatedTripleQuoted_ExpectEndOfText() -> None:
   assert PythonFStringLiteral.skip_string_literal( "'''abc", 0 ) == 6
