import assert from 'node:assert/strict';
import test from 'node:test';

import { MessageFragment } from '../../../scripts/banners/messageFragment.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const CLOSED_TODAY = 'Closed today';
const OFF_FOR_THE_SEASON = 'Off for the season';

function _installCreateElementNS() {
   document.createElementNS = (ns, tagName) => {
      const node = document.createElement(tagName);
      node.namespaceURI = ns;
      return node;
   };
}


function _getIconClass(bannerEl) {
   const iconEl = bannerEl.querySelector('.off-display-closed-icon');
   return iconEl.children[0].getAttribute('class');
}

function _installTooltip() {
   const tooltipEl = document.createElement('div');
   tooltipEl.id = 'tooltip';
   const scrollEl = document.createElement('div');
   scrollEl.className = 'tooltip-scroll';
   tooltipEl.appendChild(scrollEl);
   document.body.appendChild(tooltipEl);
   document.getElementById = (id) => id === 'tooltip' ? tooltipEl : null;
   return tooltipEl;
}

installDomTestHooks({ before: _installCreateElementNS });


test('Test_CreateSingleMessageBanner_TestEmpty_ExpectUnchanged', () => {
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);
   const beforeCount = document.body.children.length;

   banner.sync({});

   assert.equal(document.body.children.length, beforeCount);
});


test('Test_CreateSingleMessageBanner_TestMessage_ExpectShown', () => {
   const message = CLOSED_TODAY;
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);

   banner.sync({ closed_message: message });
   const el = document.body.children.at(Position.LAST);

   assert.equal(el.className, 'off-display-closed-banner');
   assert.equal(el.style.display, 'flex');
   assert.equal(el.style.getPropertyValue('--alert-banner-width'), '');
   assert.match(el.textContent, new RegExp(message));
});


test('Test_CreateSingleMessageBanner_TestUpdatedMessage_ExpectSameElement', () => {
   const firstMessage = CLOSED_TODAY;
   const nextMessage = 'Still closed';
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);
   banner.sync({ closed_message: firstMessage });
   const el = document.body.children.at(Position.LAST);

   banner.sync({ closed_message: nextMessage });

   assert.equal(document.body.children.at(Position.LAST), el);
   assert.match(el.textContent, new RegExp(nextMessage));
});


test('Test_CreateMessageBanner_TestOffDisplayForSeason_ExpectSeasonStyleAndSnowflake', () => {
   const banner = MessageFragment.createMessageBanner({
      getMessages: item => [item.message],
      isOffDisplayForSeason: item => item.isSeason,
   });

   banner.sync({ message: OFF_FOR_THE_SEASON, isSeason: true });
   const el = document.body.children.at(Position.LAST);

   assert.equal(el.classList.contains('off-display-closed-banner--season'), true);
   assert.equal(_getIconClass(el), 'off-display-snowflake-icon');
});


test('Test_CreateMessageBanner_TestSeasonThenRegular_ExpectWarningRestored', () => {
   const banner = MessageFragment.createMessageBanner({
      getMessages: item => [item.message],
      isOffDisplayForSeason: item => item.isSeason,
   });
   banner.sync({ message: OFF_FOR_THE_SEASON, isSeason: true });
   const el = document.body.children.at(Position.LAST);

   banner.sync({ message: 'Temporarily off display', isSeason: false });

   assert.equal(el.classList.contains('off-display-closed-banner--season'), false);
   assert.equal(_getIconClass(el), 'off-display-warning-icon');
});


test('Test_CreateSingleMessageBanner_TestHide_ExpectHidden', () => {
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);
   banner.sync({ closed_message: CLOSED_TODAY });
   const el = document.body.children.at(Position.LAST);
   banner.hide();

   assert.equal(el.style.display, 'none');
});


test('Test_CreateMessageBanner_TestGetText_ExpectMessagesJoinedWhileShown', () => {
   const banner = MessageFragment.createMessageBanner({
      getMessages: item => item.messages,
   });

   assert.equal(banner.getText(), '');

   banner.sync({ messages: ['Off display.', 'Visible via the Zoomobile.'] });
   assert.equal(banner.getText(), 'Off display. Visible via the Zoomobile.');

   banner.hide();
   assert.equal(banner.getText(), '');
});


test('Test_CreateMessageBanner_TestSyncEmptyAfterShown_ExpectTextCleared', () => {
   const banner = MessageFragment.createSingleMessageBanner((item) => item.closed_message);
   banner.sync({ closed_message: CLOSED_TODAY });

   banner.sync({});

   assert.equal(banner.getText(), '');
});


test('Test_CreateSingleMessageBanner_TestTooltipPresent_ExpectBannerInsideTooltip', () => {
   const tooltipEl = _installTooltip();
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);

   banner.sync({ closed_message: CLOSED_TODAY });

   assert.equal(tooltipEl.children[0].children.length, 1);
   assert.equal(tooltipEl.children[0].children[0].className, 'off-display-closed-banner');
});


test('Test_CreateSingleMessageBanner_TestTooltipEmptied_ExpectBannerReattachedOnSync', () => {
   const tooltipEl = _installTooltip();
   const banner = MessageFragment.createSingleMessageBanner((item) => item?.closed_message);
   banner.sync({ closed_message: CLOSED_TODAY });
   const bannerEl = tooltipEl.children[0].children[0];

   tooltipEl.children[0].replaceChildren();
   banner.sync({ closed_message: CLOSED_TODAY });

   assert.equal(tooltipEl.children[0].children.length, 1);
   assert.equal(tooltipEl.children[0].children[0], bannerEl);
});
