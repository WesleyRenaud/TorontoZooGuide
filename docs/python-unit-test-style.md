# Python Unit Test Style

Enforced in CI by `tools/lint/python_unit_test_style.py` (`npm run lint:py`).

## Test file names

- One test file per production module.
- Mirror the `api/` path under `tests/api/`.
- Use the `_tests.py` suffix.

| Production file | Test file |
|---|---|
| `api/models/animal_diff.py` | `tests/api/models/animal_diff_tests.py` |
| `api/itinerary/scheduling/items/schedule_item_travel_time_calculator.py` | `tests/api/itinerary/scheduling/items/schedule_item_travel_time_calculator_tests.py` |

The test file stem must match the production module stem exactly. Do not add extra suffixes, and do not create multiple test files for the same production module.

```python
# ❌ BAD — extra suffix; animal_coordinator.py already has animal_coordinator_tests.py
# tests/api/animals/coordinators/animal_coordinator_saved_itinerary_tests.py

# ✅ GOOD
# tests/api/animals/coordinators/animal_coordinator_tests.py
```

## Test function names

Default pattern:

`Test_[Method]_Test[Scenario]_Expect[Outcome]`

- **Method** — method or function under test, in PascalCase.
- **Scenario** — input or condition being exercised.
- **Outcome** — expected result or behavior.

```python
def Test_WalkNodeIdForAnimal_TestKnownAnimal_ExpectResolvedNode() -> None:
   ...

def Test_GetRestaurantNames_TestProviderNames_ExpectReturned() -> None:
   ...
```

## Arrange, act, assert

Every non-parametrized test uses blank-line arrange / act / assert. Assign the
act to a named result. Do not label the sections with comments.

Expected values must come from arranged inputs, the arranged object, or
production helpers — never from a second copy of the same literal, and never
from a number that was calculated by hand.

A display clock (`1:00 PM`, `10:00 AM`, `1:45:30 PM`, including one inside a
longer phrase) is built with `DateValues.display_time_string`. The tests for
that method keep the literal they assert. A clock that method cannot produce
(`0:00 AM`, `13:00 PM`) stays written out, as does website text such as
`9:30am`.

A display date (`June 15, 2026`, including one inside a longer phrase) is
built with `DateValues.display_date_string`. A weekday plus that date
(`Wednesday, November 4, 2026`) is built with
`DateValues.format_display_weekday`. The tests for those methods keep the
literal they assert.

A date key (`2026-11-01`, including one inside a longer phrase) is built with
`DateValues.date_key_string`. The tests for that method keep the literal they
assert. A date that is not a real calendar day (`2026-02-30`, `2026-13-01`)
stays written out.

A time key (`09:30`, `09:30:15`, including one inside a longer phrase) is
built with `DateValues.time_key_string`. The tests for that method keep the
literal they assert. A value that is not a real clock (`25:00`) stays written
out.

Any other single-line phrase may appear as a literal only once in a test
file. That one occurrence is a module-level constant, placed with the other
file constants before helpers and tests. Every
later use refers to the name. A string used once may stay inline. SQL,
string-catalog keys, and docstrings are not fixture values.

```python
OPEN_TIME = DateValues.display_time_string( time( 10, 0 ) )
AFRICAN_LION = 'African Lion'


def Test_Build_TestLionAtOpen_ExpectScheduled() -> None:
   animal = Animal( species=AFRICAN_LION )

   result = scheduler.build( animal, OPEN_TIME )

   assert result.species == animal.species
   assert result.start_time == OPEN_TIME
```

```python
def Test_MinutesToSeconds_TestMinutes_ExpectSeconds() -> None:
   duration_minutes = 6

   seconds = DurationValues.minutes_to_seconds( duration_minutes )

   assert seconds == duration_minutes * 60


def Test_ToDict_TestBooleanFlags_ExpectFrontendShape() -> None:
   animal = Animal(
      species='Amur Tiger',
      has_limited_viewing_schedule=1,
      viewing_alert_messages=[] )

   result = animal.to_dict()

   assert result[ 'species' ] == animal.species
   assert result[ 'has_limited_viewing_schedule' ] is ValueConversion.as_boolean(
      animal.has_limited_viewing_schedule )
```

Parametrized table-driven tests may use the short form `Test_[Method]` when decorated with `@pytest.mark.parametrize`:

```python
@pytest.mark.parametrize( 'value, expected', [ ( True, True ), ( 0, False ) ] )
def Test_AsBoolean( value: Any, expected: bool ) -> None:
   ...
```

## No classes or methods inside tests

Do not define a class, or a method on a class, inside a `Test_` function. Put the class with the other module-level stubs, before the tests.

```python
# ❌ BAD
def Test_Today_TestUtcAfterMidnight_ExpectEasternDate() -> None:
   class Clock( datetime ):
      @classmethod
      def now( cls, tz: tzinfo | None = None ) -> datetime:
         ...

# ✅ GOOD
class _Clock( datetime ):
   @classmethod
   def now( cls, tz: tzinfo | None = None ) -> datetime:
      ...


def Test_Today_TestUtcAfterMidnight_ExpectEasternDate() -> None:
   ...
```

Enforced by `tools/lint/python_unit_test_style.py`.

## Helpers and tests grouped

Keep this top-to-bottom order. Do not place helpers, constants, or fixtures between `Test_` functions.

```
imports
constants
private helpers (def _...)
module-level test data / stubs
@pytest.fixture definitions
all Test_... functions
```

## Imports

All `import` and `from ... import ...` statements must appear at the top of the file, after any `from __future__` imports and the module docstring. Never place imports inside functions, test bodies, or class bodies.

```python
# ❌ BAD
def Test_Build_TestUntimedEncounter_ExpectTalkOnly() -> None:
   from dataclasses import dataclass, replace

# ✅ GOOD
from dataclasses import dataclass, replace
```

Enforced by `tools/lint/python_import_style.py`.

## Request connection stubs

Do not define a local `StubConnection` class to satisfy `Types.Connection` typing. Use the shared helpers in `tests/api/api_test_support/request_connection_test_support.py`:

- `STUB_REQUEST_CONNECTION` — when a test passes a connection object directly
- `stub_request_connection` pytest fixture (in `tests/api/conftest.py`) — when coordinators call `RequestConnectionProvider.get()`

If a test needs connection behavior (for example `commit()`), define a focused stub in that file only, as in `opening_schedule_conflict_saver_tests.py`.
