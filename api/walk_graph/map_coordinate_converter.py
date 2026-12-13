from __future__ import annotations

from .map_pixel_coordinate import MapPixelCoordinate


class MapCoordinateConverter():
   @classmethod
   def percent_to_px(
         cls,
         x_percent: float,
         y_percent: float,
         *,
         map_width_px: int,
         map_height_px: int ) -> MapPixelCoordinate:
      return MapPixelCoordinate(
         x_percent / 100 * map_width_px,
         y_percent / 100 * map_height_px,
      )
