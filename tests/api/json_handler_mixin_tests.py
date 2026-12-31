from __future__ import annotations

from api_test_support.post_handler import make_handler
from api_test_support.post_handler import response_json


JSON_CONTENT_TYPE = 'application/json'
SUCCESS_PAYLOAD = { 'success': True }


def Test_WriteJson_TestSuccessPayload_ExpectContentLengthAndBody() -> None:
   handler = make_handler()

   handler._write_json( SUCCESS_PAYLOAD )

   body = handler.wfile.getvalue()

   assert handler.statuses == [ 200 ]
   assert ( 'Content-type', JSON_CONTENT_TYPE ) in handler.sent_headers
   assert ( 'Content-Length', str( len( body ) ) ) in handler.sent_headers
   assert response_json( handler ) == SUCCESS_PAYLOAD


def Test_WriteJson_TestCustomStatus_ExpectStatusAndContentLength() -> None:
   handler = make_handler()
   payload = { 'success': False }

   handler._write_json( payload, 409 )

   body = handler.wfile.getvalue()

   assert handler.statuses == [ 409 ]
   assert ( 'Content-Length', str( len( body ) ) ) in handler.sent_headers
   assert response_json( handler ) == payload
