from __future__ import annotations

from tools.lint.class_neighbours import ClassNeighbours


def Test_ClassNeighbours_TestClassNameAndNeighbourNames_ExpectStoredValues() -> None:
   class_neighbours = ClassNeighbours( 'Leaf', { 'Mid', 'Mixin' } )

   assert class_neighbours.class_name == 'Leaf'
   assert class_neighbours.neighbour_names == { 'Mid', 'Mixin' }


def Test_ClassNeighbours_TestNoNeighbours_ExpectEmptyNeighbourNames() -> None:
   assert ClassNeighbours( 'Zoo', set() ).neighbour_names == set()
