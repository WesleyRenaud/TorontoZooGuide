from __future__ import annotations

import tokenize

from tools.lint.class_header_end_line import ClassHeaderEndLine
from tools.lint.class_header_scan import ClassHeaderScan
from tools.lint.python_class_header_end_lines import PythonClassHeaderEndLines


def Test_SourceTokens_TestSource_ExpectTokensWithoutEndMarker() -> None:
   tokens = PythonClassHeaderEndLines.source_tokens( 'class A():\n   pass\n' )

   assert 'class' in [ token.string for token in tokens ]
   assert all( token.type != tokenize.ENDMARKER for token in tokens )


def Test_IsClassKeyword_TestClassKeyword_ExpectTrue() -> None:
   assert PythonClassHeaderEndLines.is_class_keyword(
      PythonClassHeaderEndLines.source_tokens( 'class A():\n   pass\n' )[ 1 ] ) == True


def Test_IsClassKeyword_TestOtherName_ExpectFalse() -> None:
   assert PythonClassHeaderEndLines.is_class_keyword(
      PythonClassHeaderEndLines.source_tokens( 'classes = 1\n' )[ 1 ] ) == False


def Test_IsClassKeyword_TestNonNameToken_ExpectFalse() -> None:
   assert PythonClassHeaderEndLines.is_class_keyword(
      PythonClassHeaderEndLines.source_tokens( '( 1 )\n' )[ 1 ] ) == False


def Test_FindHeaderEndLine_TestSingleLineHeader_ExpectHeaderEndLine() -> None:
   tokens = PythonClassHeaderEndLines.source_tokens( 'class A():\n   pass\n' )

   assert PythonClassHeaderEndLines.find_header_end_line( tokens, 2 ) == ClassHeaderScan( 6, 1 )


def Test_FindHeaderEndLine_TestMultiLineHeaderWithNestedBrackets_ExpectLastHeaderLine() -> None:
   tokens = PythonClassHeaderEndLines.source_tokens( 'class A(\n      B[ 0 ],\n      C ):\n   pass\n' )

   assert PythonClassHeaderEndLines.find_header_end_line( tokens, 2 ).header_end_line == 3


def Test_FindHeaderEndLine_TestNoHeaderColon_ExpectZeroHeaderEndLine() -> None:
   tokens = PythonClassHeaderEndLines.source_tokens( 'class A\n' )

   assert PythonClassHeaderEndLines.find_header_end_line( tokens, 2 ) == ClassHeaderScan(
      len( tokens ),
      0 )


def Test_GetHeaderEndLines_TestNoClasses_ExpectEmptyList() -> None:
   assert PythonClassHeaderEndLines.get_header_end_lines( 'VALUE = 1\n' ) == []


def Test_GetHeaderEndLines_TestMultipleClasses_ExpectHeaderForEachClass() -> None:
   assert PythonClassHeaderEndLines.get_header_end_lines(
      'class A():\n   class B(\n         C ):\n      pass\n' ) == [
      ClassHeaderEndLine( 1, 1 ),
      ClassHeaderEndLine( 2, 3 ),
   ]


def Test_GetHeaderEndLines_TestBracesAndUnclosedHeader_ExpectOnlyClosedHeader() -> None:
   assert PythonClassHeaderEndLines.get_header_end_lines(
      'class A( { 1: 2 } ):\n   pass\n\nclass B\n' ) == [
      ClassHeaderEndLine( 1, 1 ),
   ]


def Test_HeaderEndLineFor_TestKnownClassLine_ExpectHeaderEndLine() -> None:
   assert PythonClassHeaderEndLines.header_end_line_for(
      [ ClassHeaderEndLine( 1, 1 ), ClassHeaderEndLine( 4, 6 ) ],
      4 ) == 6


def Test_HeaderEndLineFor_TestUnknownClassLine_ExpectZero() -> None:
   assert PythonClassHeaderEndLines.header_end_line_for(
      [ ClassHeaderEndLine( 1, 1 ) ],
      9 ) == 0
