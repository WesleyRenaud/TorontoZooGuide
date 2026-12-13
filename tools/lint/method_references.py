from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class MethodReferences:
   qualified: dict[ str, set[ str ] ] = field( default_factory=dict )
   unqualified: set[ str ] = field( default_factory=set )
