from __future__ import annotations

import json
import subprocess
import sys
import time

from tools.fix.required_check import RequiredCheck


class RequiredCheckWaiter():
   REQUIRED_CHECKS = (
      'coverage-api',
      'coverage-scripts',
      'lint',
      'accessibility',
   )
   PASSING_BUCKETS = ( 'pass', 'skipping' )
   FAILING_BUCKETS = ( 'fail', 'cancel' )
   PASSED = 'passed'
   FAILED = 'failed'
   PENDING = 'pending'
   WAIT_LIMIT_SECONDS = 20 * 60
   POLL_SECONDS = 10


   @classmethod
   def read_checks( cls, branch: str ) -> list[ RequiredCheck ]:
      result = subprocess.run(
         [
            'gh',
            'pr',
            'checks',
            branch,
            '--required',
            '--json',
            'name,bucket',
         ],
         capture_output=True,
         text=True,
         check=False,
      )

      if result.stdout.strip() == '':
         return []

      rows = json.loads( result.stdout )
      return [
         RequiredCheck( row[ 'name' ], row[ 'bucket' ] )
         for row in rows
      ]


   @classmethod
   def bucket_for( cls, checks: list[ RequiredCheck ], name: str ) -> str | None:
      for check in checks:
         if check.name == name:
            return check.bucket

      return None


   @classmethod
   def outcome( cls, checks: list[ RequiredCheck ] ) -> str:
      buckets = [
         cls.bucket_for( checks, name )
         for name in cls.REQUIRED_CHECKS
      ]

      if any( bucket in cls.FAILING_BUCKETS for bucket in buckets ):
         return cls.FAILED

      if all( bucket in cls.PASSING_BUCKETS for bucket in buckets ):
         return cls.PASSED

      return cls.PENDING


   @classmethod
   def wait( cls, branch: str ) -> bool:
      deadline = time.monotonic() + cls.WAIT_LIMIT_SECONDS

      while True:
         outcome = cls.outcome( cls.read_checks( branch ) )

         if outcome == cls.PASSED:
            return True

         if outcome == cls.FAILED or time.monotonic() >= deadline:
            return False

         time.sleep( cls.POLL_SECONDS )


   @classmethod
   def main( cls ) -> int:
      if cls.wait( sys.argv[ 1 ] ):
         return 0

      return 1


if __name__ == '__main__':
   raise SystemExit( RequiredCheckWaiter.main() )
