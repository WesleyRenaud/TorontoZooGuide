from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClassNeighbours:
   class_name: str
   neighbour_names: set[ str ]
