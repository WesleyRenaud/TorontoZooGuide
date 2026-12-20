from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClassParents:
   class_name: str
   parent_names: list[ str ]
