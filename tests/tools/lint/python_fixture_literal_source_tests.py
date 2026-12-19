from __future__ import annotations

import ast

from tools.lint.python_fixture_literal_source import PythonFixtureLiteralSource

WITH_IMPORTS = 'import os\n\nVALUE = 1\n'
WITH_DOCSTRING = '\'\'\'Doc.\'\'\' \n\nimport os\n'
ONLY_DOCSTRING = '\'\'\'Doc.\'\'\' \n'
NO_HEADER = 'VALUE = 1\n'


def Test_LineStarts_TestTwoLines_ExpectOffsets() -> None:
   assert PythonFixtureLiteralSource.line_starts( 'ab\ncd' ) == [ 0, 3 ]


def Test_LineStarts_TestTrailingNewline_ExpectFinalOffset() -> None:
   assert PythonFixtureLiteralSource.line_starts( 'ab\n' ) == [ 0, 3 ]


def Test_SourcePosition_TestMultibyteCharacter_ExpectCharacterOffset() -> None:
   source = 'x = \'é\'\n'
   starts = PythonFixtureLiteralSource.line_starts( source )

   assert PythonFixtureLiteralSource.source_position( source, starts, 1, 7 ) == 6


def Test_SourcePosition_TestSecondLine_ExpectOffset() -> None:
   source = 'ab\ncd\n'
   starts = PythonFixtureLiteralSource.line_starts( source )

   assert PythonFixtureLiteralSource.source_position( source, starts, 2, 1 ) == 4


def Test_StatementSpan_TestStatement_ExpectLineSpan() -> None:
   source = 'A = 1\nB = 2\n'
   starts = PythonFixtureLiteralSource.line_starts( source )
   statement = ast.parse( source ).body[ 0 ]

   assert PythonFixtureLiteralSource.statement_span( starts, statement, len( source ) ) == ( 0, 6 )


def Test_StatementSpan_TestLastStatementWithoutNewline_ExpectSourceEnd() -> None:
   source = 'A = 1\nB = 2'
   starts = PythonFixtureLiteralSource.line_starts( source )
   statement = ast.parse( source ).body[ 1 ]

   assert PythonFixtureLiteralSource.statement_span( starts, statement, len( source ) ) == ( 6, 11 )


def Test_QuoteLiteral_TestPlainValue_ExpectSingleQuotes() -> None:
   assert PythonFixtureLiteralSource.quote_literal( 'plain' ) == "'plain'"


def Test_QuoteLiteral_TestSingleQuote_ExpectRepr() -> None:
   value = "it's"

   assert PythonFixtureLiteralSource.quote_literal( value ) == repr( value )


def Test_QuoteLiteral_TestBackslash_ExpectRepr() -> None:
   value = 'back\\slash'

   assert PythonFixtureLiteralSource.quote_literal( value ) == repr( value )


def Test_InsertOffset_TestImports_ExpectAfterImports() -> None:
   starts = PythonFixtureLiteralSource.line_starts( WITH_IMPORTS )

   assert PythonFixtureLiteralSource.insert_offset(
      ast.parse( WITH_IMPORTS ),
      starts,
      WITH_IMPORTS ) == len( 'import os\n' ) + 1


def Test_InsertOffset_TestDocstringAndImport_ExpectAfterImport() -> None:
   starts = PythonFixtureLiteralSource.line_starts( WITH_DOCSTRING )

   assert PythonFixtureLiteralSource.insert_offset(
      ast.parse( WITH_DOCSTRING ),
      starts,
      WITH_DOCSTRING ) == len( WITH_DOCSTRING )


def Test_InsertOffset_TestOnlyDocstring_ExpectAfterDocstring() -> None:
   starts = PythonFixtureLiteralSource.line_starts( ONLY_DOCSTRING )

   assert PythonFixtureLiteralSource.insert_offset(
      ast.parse( ONLY_DOCSTRING ),
      starts,
      ONLY_DOCSTRING ) == 0


def Test_InsertOffset_TestNoHeader_ExpectStart() -> None:
   starts = PythonFixtureLiteralSource.line_starts( NO_HEADER )

   assert PythonFixtureLiteralSource.insert_offset(
      ast.parse( NO_HEADER ),
      starts,
      NO_HEADER ) == 0


def Test_InsertOffset_TestFromImportAtEndWithoutNewline_ExpectSourceEnd() -> None:
   source = 'from os import path'

   assert PythonFixtureLiteralSource.insert_offset(
      ast.parse( source ),
      PythonFixtureLiteralSource.line_starts( source ),
      source ) == len( source )
