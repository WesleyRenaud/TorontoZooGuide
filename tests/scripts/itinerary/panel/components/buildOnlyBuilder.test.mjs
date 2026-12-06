import assert from 'node:assert/strict';
import test from 'node:test';

import { BuildOnlyBuilder } from '../../../../../scripts/itinerary/panel/components/buildOnlyBuilder.js';
import { ItineraryPanelFocus } from '../../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../../scripts/strings.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_RenderBuildOnly_TestBody_ExpectBuildButton', () => {
   const events = [];
   window.dispatchEvent = (event) => {
      events.push(event.type);
      return true;
   };
   const body = document.createElement('div');

   BuildOnlyBuilder.renderBuildOnly(body);
   const button = body.children.at(Position.FIRST).children.at(Position.FIRST);

   assert.equal(button.className, 'itin-panel-build-btn');
   assert.equal(button.textContent, Strings.itinerary.actions.build);
   button.click();
   assert.deepEqual(events, ['tzg:editItinerary']);
});


test('Test_RenderBuildOnly_TestBuildButton_ExpectEditFocusKey', () => {
   const body = document.createElement('div');

   BuildOnlyBuilder.renderBuildOnly(body);
   const button = body.querySelector('.itin-panel-build-btn');

   assert.equal(
      button.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR),
      ItineraryPanelFocus.KEY_EDIT_ITINERARY
   );
});
