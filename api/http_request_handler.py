from __future__ import annotations

from http.server import BaseHTTPRequestHandler
import os
from typing import Any
from urllib.parse import unquote
from urllib.parse import urlparse

from .json_handler_mixin import JsonHandlerMixin
from .request_connection_provider import RequestConnectionProvider
from .routes.get_route_registry import GetRouteRegistry
from .routes.post_route_registry import PostRouteRegistry
from .static.static_file_handler_mixin import StaticFileHandlerMixin
from .static.static_page_routes import StaticPageRoutes


class HttpRequestHandler( JsonHandlerMixin, StaticFileHandlerMixin, BaseHTTPRequestHandler ):
   QUIET_HTTP_LOG_ENV = 'TZG_QUIET_HTTP_LOG'
   protocol_version = 'HTTP/1.1'
   timeout = 5
   _unread_body_bytes = 0


   def handle_one_request( self ) -> None:
      self._unread_body_bytes = 0

      try:
         super().handle_one_request()
      finally:
         self._drain_unread_body()


   def parse_request( self ) -> bool:
      if not super().parse_request():
         return False

      self._unread_body_bytes = self._content_length_header()
      return True


   def _content_length_header( self ) -> int:
      raw_length = self.headers.get( 'Content-Length' )

      if raw_length is None:
         return 0

      return int( raw_length )


   def _drain_unread_body( self ) -> None:
      if self._unread_body_bytes <= 0:
         return

      self.rfile.read( self._unread_body_bytes )
      self._unread_body_bytes = 0


   def _read_json_body( self ) -> dict[ str, Any ]:
      data = super()._read_json_body()
      self._unread_body_bytes = 0
      return data


   def log_message( self, format: str, *args: Any ) -> None:
      if os.environ.get( HttpRequestHandler.QUIET_HTTP_LOG_ENV ) == '1':
         return

      super().log_message( format, *args )


   def do_GET( self ) -> None:
      parsed = urlparse( self.path )
      path = unquote( parsed.path )

      route = GetRouteRegistry.ROUTES.get( path )

      if route is not None:
         route( self )
         return

      for prefix, prefix_route in StaticPageRoutes.PREFIX_ROUTES.items():
         if path.startswith( prefix ):
            prefix_route( self )
            return

      self.send_error( 404, "Not Found" )


   @RequestConnectionProvider.with_db_connection
   def do_POST( self ) -> None:
      route = PostRouteRegistry.ROUTES.get( self.path )

      if route is not None:
         route( self )
         return

      self.send_error( 404, "Not Found" )
