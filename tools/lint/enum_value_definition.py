from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class EnumValueDefinition:
   path: Path
   line: int
   name: str
   value: str
   class_names: list[ str ]
