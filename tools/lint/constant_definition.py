from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class ConstantDefinition:
   path: Path
   line: int
   name: str
