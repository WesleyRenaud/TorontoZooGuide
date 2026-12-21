from __future__ import annotations

from tools.lint.class_header_end_line import ClassHeaderEndLine


def Test_ClassHeaderEndLine_TestClassLineAndHeaderEndLine_ExpectStoredValues() -> None:
   header = ClassHeaderEndLine( 1, 3 )

   assert header.class_line == 1
   assert header.header_end_line == 3
