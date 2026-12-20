from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClassFamily:
   class_name: str
   member_names: set[ str ]
