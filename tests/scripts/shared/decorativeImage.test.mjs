import assert from 'node:assert/strict';
import test from 'node:test';

import { DecorativeImage } from '../../../scripts/shared/decorativeImage.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_Mark_TestImage_ExpectDecorativeAlt', () => {
   const image = document.createElement('img');
   const previousAlt = 'named';
   image.alt = previousAlt;

   DecorativeImage.mark(image);

   assert.equal(image.getAttribute('alt'), DecorativeImage.DECORATIVE_ALT);
   assert.equal(DecorativeImage.DECORATIVE_ALT, '');
});
