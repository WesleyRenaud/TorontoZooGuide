import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { Position } from '../../../../scripts/shared/enums/position.js';
import positionValues from '../../../../shared/enums/position.json' with { type: 'json' };

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const KOMODO_DRAGON = 'Komodo Dragon';
const SNOW_LEOPARD = TestPlaces.animals.SNOW_LEOPARD;
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..');


test('Test_Position_TestSharedJson_ExpectSingleSourceOfTruth', () => {
   const diskValues = JSON.parse(
      readFileSync(path.join(root, 'shared/enums/position.json'), 'utf8')
   );

   const mapped = Object.fromEntries(
      Object.keys(positionValues).map((key) => [key, Position[key]])
   );

   assert.deepEqual(mapped, positionValues);
   assert.deepEqual(positionValues, diskValues);
});


test('Test_Position_TestFirst_ExpectFirstItem', () => {
   const first = AFRICAN_LION;
   const items = [first, AMUR_TIGER, SNOW_LEOPARD, KOMODO_DRAGON];

   const item = items[Position.FIRST];

   assert.equal(item, first);
});


test('Test_Position_TestSecond_ExpectSecondItem', () => {
   const second = AMUR_TIGER;
   const items = [AFRICAN_LION, second, SNOW_LEOPARD, KOMODO_DRAGON];

   const item = items[Position.SECOND];

   assert.equal(item, second);
});


test('Test_Position_TestThird_ExpectThirdItem', () => {
   const third = SNOW_LEOPARD;
   const items = [AFRICAN_LION, AMUR_TIGER, third, KOMODO_DRAGON];

   const item = items[Position.THIRD];

   assert.equal(item, third);
});


test('Test_Position_TestFourth_ExpectFourthItem', () => {
   const fourth = KOMODO_DRAGON;
   const items = [AFRICAN_LION, AMUR_TIGER, SNOW_LEOPARD, fourth];

   const item = items[Position.FOURTH];

   assert.equal(item, fourth);
});


test('Test_Position_TestLast_ExpectLastItem', () => {
   const last = KOMODO_DRAGON;
   const items = [AFRICAN_LION, AMUR_TIGER, SNOW_LEOPARD, last];

   const item = items.at(Position.LAST);

   assert.equal(item, last);
});
