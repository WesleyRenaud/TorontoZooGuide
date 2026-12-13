from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class MethodDefinition:
   path: Path
   line: int
   class_name: str
   name: str
