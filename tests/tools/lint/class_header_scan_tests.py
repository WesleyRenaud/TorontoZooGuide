from __future__ import annotations

from tools.lint.class_header_scan import ClassHeaderScan


def Test_ClassHeaderScan_TestNextIndexAndHeaderEndLine_ExpectStoredValues() -> None:
   scan = ClassHeaderScan( 5, 2 )

   assert scan.next_index == 5
   assert scan.header_end_line == 2
