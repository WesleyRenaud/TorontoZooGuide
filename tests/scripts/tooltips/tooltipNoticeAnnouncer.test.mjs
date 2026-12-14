import assert from 'node:assert/strict';
import test from 'node:test';

import { TooltipNoticeAnnouncer } from '../../../scripts/tooltips/tooltipNoticeAnnouncer.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const IN_DIALOG = 'In dialog';
const IN_PAGE = 'In page';

installDomTestHooks();


function _findStatusRegions(parentEl) {
   return parentEl.children.filter((child) => child.getAttribute('role') === 'status');
}


test('Test_CreateTooltipNoticeAnnouncer_TestCreated_ExpectEmptyPageRegionInBody', () => {
   TooltipNoticeAnnouncer.createTooltipNoticeAnnouncer({ tooltipEl: document.createElement('div') });

   const [pageRegion] = _findStatusRegions(document.body);

   assert.equal(pageRegion.className, 'sr-only');
   assert.equal(pageRegion.getAttribute('aria-live'), 'polite');
   assert.equal(pageRegion.getAttribute('aria-atomic'), 'true');
   assert.equal(pageRegion.textContent, '');
});


test('Test_CreateTooltipNoticeAnnouncer_TestAttachToDialog_ExpectRegionInsideDialog', () => {
   const tooltipEl = document.createElement('div');
   const announcer = TooltipNoticeAnnouncer.createTooltipNoticeAnnouncer({ tooltipEl });

   assert.deepEqual(_findStatusRegions(tooltipEl), []);

   announcer.attachToDialog();
   const [dialogRegion] = _findStatusRegions(tooltipEl);

   assert.equal(dialogRegion.getAttribute('aria-live'), 'polite');
   assert.equal(dialogRegion.textContent, '');
});


test('Test_CreateTooltipNoticeAnnouncer_TestAnnounce_ExpectOnlyTargetRegionUpdated', () => {
   const tooltipEl = document.createElement('div');
   const announcer = TooltipNoticeAnnouncer.createTooltipNoticeAnnouncer({ tooltipEl });
   announcer.attachToDialog();
   const [pageRegion] = _findStatusRegions(document.body);
   const [dialogRegion] = _findStatusRegions(tooltipEl);

   announcer.announceInDialog(IN_DIALOG);

   assert.equal(dialogRegion.textContent, IN_DIALOG);
   assert.equal(pageRegion.textContent, '');

   announcer.announceInPage(IN_PAGE);

   assert.equal(pageRegion.textContent, IN_PAGE);
   assert.equal(dialogRegion.textContent, IN_DIALOG);
});


test('Test_CreateTooltipNoticeAnnouncer_TestClear_ExpectBothRegionsEmpty', () => {
   const tooltipEl = document.createElement('div');
   const announcer = TooltipNoticeAnnouncer.createTooltipNoticeAnnouncer({ tooltipEl });
   announcer.attachToDialog();
   const [pageRegion] = _findStatusRegions(document.body);
   const [dialogRegion] = _findStatusRegions(tooltipEl);
   announcer.announceInPage(IN_PAGE);
   announcer.announceInDialog(IN_DIALOG);

   announcer.clear();

   assert.equal(pageRegion.textContent, '');
   assert.equal(dialogRegion.textContent, '');
});
