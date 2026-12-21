from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClassHeaderScan:
   next_index: int
   header_end_line: int
