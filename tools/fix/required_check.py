from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RequiredCheck:
   name: str
   bucket: str
