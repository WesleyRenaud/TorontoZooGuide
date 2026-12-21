from __future__ import annotations

from tools.lint.python_blank_lines import PythonBlankLines


def Test_IsBlankLine_TestEmptyLine_ExpectTrue() -> None:
   assert PythonBlankLines.is_blank_line( '' ) == True


def Test_IsBlankLine_TestWhitespaceLine_ExpectTrue() -> None:
   assert PythonBlankLines.is_blank_line( '   ' ) == True


def Test_IsBlankLine_TestTextLine_ExpectFalse() -> None:
   assert PythonBlankLines.is_blank_line( '   return 1' ) == False


def Test_CountBlankLines_TestBlankLinesInRange_ExpectBlankLineCount() -> None:
   assert PythonBlankLines.count_blank_lines(
      [ 'pass', '', '   ', '# comment', '' ],
      2,
      6 ) == 3


def Test_CountBlankLines_TestEmptyRange_ExpectZero() -> None:
   assert PythonBlankLines.count_blank_lines( [ '', '' ], 2, 2 ) == 0


def Test_CountBlankLinesAfter_TestBlankLinesFollowedByText_ExpectConsecutiveCount() -> None:
   assert PythonBlankLines.count_blank_lines_after(
      [ 'class A():', '', '', '   first', '' ],
      1 ) == 2


def Test_CountBlankLinesAfter_TestTextOnNextLine_ExpectZero() -> None:
   assert PythonBlankLines.count_blank_lines_after( [ 'class B():', '   second' ], 1 ) == 0


def Test_CountBlankLinesAfter_TestBlankLinesToEndOfFile_ExpectCountToEnd() -> None:
   assert PythonBlankLines.count_blank_lines_after( [ 'class C():', '', '' ], 1 ) == 2


def Test_CountBlankLinesBefore_TestBlankLinesPrecededByText_ExpectConsecutiveCount() -> None:
   assert PythonBlankLines.count_blank_lines_before(
      [ 'def first() -> None:', '', '', 'def second() -> None:' ],
      4 ) == 2


def Test_CountBlankLinesBefore_TestTextOnPreviousLine_ExpectZero() -> None:
   assert PythonBlankLines.count_blank_lines_before( [ 'def third() -> None:', 'def fourth() -> None:' ], 2 ) == 0


def Test_CountBlankLinesBefore_TestBlankLinesFromStartOfFile_ExpectCountToStart() -> None:
   assert PythonBlankLines.count_blank_lines_before( [ '', '', 'def fifth() -> None:' ], 3 ) == 2


def Test_CountBlankLinesBefore_TestFirstLine_ExpectZero() -> None:
   assert PythonBlankLines.count_blank_lines_before( [ 'def sixth() -> None:' ], 1 ) == 0
