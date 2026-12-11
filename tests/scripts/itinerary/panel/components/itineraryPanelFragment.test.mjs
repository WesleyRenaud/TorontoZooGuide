import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelFocus } from '../../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { ItineraryPanelFragment } from '../../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { ItineraryPanelPopupBuilder } from '../../../../../scripts/itinerary/panel/components/itineraryPanelPopupBuilder.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks({
   before: () => {
      globalThis.requestAnimationFrame = (callback) => callback();
   },
   after: () => {
      delete globalThis.requestAnimationFrame;
   },
   afterEach: () => {
      ItineraryPanelFragment.openPopupRoots = [];
   },
});


function _captureKeydownHandlers() {
   const handlers = [];
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;

   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         handlers.push(handler);
      }
   };
   document.removeEventListener = () => {};

   return {
      handlers,
      restore() {
         document.addEventListener = originalAdd;
         document.removeEventListener = originalRemove;
      },
   };
}


function _mountPopup(onDismiss) {
   return ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      onDismiss,
   });
}


test('Test_GetItineraryOverlayMountEl_TestFlow_ExpectFlow', () => {
   const flow = document.getElementById('itineraryFlow');

   const mount = ItineraryPanelFragment.getItineraryOverlayMountEl();

   assert.equal(mount, flow);
});


test('Test_GetItineraryOverlayMountEl_TestMissingFlow_ExpectMap', () => {
   const originalGet = document.getElementById;
   const originalQuery = document.querySelector;
   const map = document.createElement('div');
   map.className = 'map-container';

   document.getElementById = () => null;
   document.querySelector = (selector) => (
      selector === `.${map.className}` ? map : originalQuery(selector)
   );

   using cleanup = deferCleanup(() => {
      document.getElementById = originalGet;
      document.querySelector = originalQuery;
   });

   const mount = ItineraryPanelFragment.getItineraryOverlayMountEl();

   assert.equal(mount, map);
});


test('Test_GetItineraryPanelMountEl_TestPanel_ExpectElement', () => {
   const panel = document.querySelector('.itinerary-panel');

   const mount = ItineraryPanelFragment.getItineraryPanelMountEl();

   assert.equal(mount, panel);
});


test('Test_GetItineraryConfirmationMountEl_TestWizardClosed_ExpectPanel', () => {
   const panel = document.querySelector('.itinerary-panel');

   const mount = ItineraryPanelFragment.getItineraryConfirmationMountEl();

   assert.equal(mount, panel);
});


test('Test_GetItineraryConfirmationMountEl_TestWizardOpen_ExpectFlow', () => {
   const flow = document.getElementById('itineraryFlow');
   const overlay = document.createElement('div');
   overlay.className = 'itin-overlay';
   flow.appendChild(overlay);

   const mount = ItineraryPanelFragment.getItineraryConfirmationMountEl();

   assert.equal(mount, flow);
});


test('Test_CreateItineraryPopupLayout_TestMessageAndActions_ExpectStructure', () => {
   const popupClassName = 'tzg-confirm';
   const title = 'Heads up';
   const message = 'Save changes?';

   const layout = ItineraryPanelFragment.createItineraryPopupLayout({
      popupClassName,
      title,
      message,
      actionButtons: [
         { key: 'cancel', label: 'Cancel' },
         { key: 'confirm', label: 'Save', className: 'tzg-popup-confirm' },
      ],
   });

   assert.ok(layout.root.classList.contains('tzg-popup'));
   assert.ok(layout.root.classList.contains(popupClassName));
   assert.equal(layout.root.querySelector('.itin-top-title')?.textContent, title);
   assert.equal(layout.root.querySelector('.tzg-popup-message')?.textContent, message);
   assert.equal(layout.closeButton, null);
   assert.ok(layout.buttonEls.cancel);
   assert.ok(layout.buttonEls.confirm);
});


test('Test_CreateItineraryPopupLayout_TestBodyContentAndClose_ExpectCloseButton', () => {
   const bodyClassName = 'custom-body';
   const bodyContent = document.createElement('div');
   bodyContent.className = bodyClassName;
   bodyContent.textContent = 'Custom';

   const layout = ItineraryPanelFragment.createItineraryPopupLayout({
      title: 'Dialog',
      bodyContent,
      showCloseButton: true,
      closeAriaLabel: Strings.itinerary.aria.closeBuilder,
      actionButtons: [],
   });

   assert.ok(layout.closeButton);
   assert.equal(layout.closeButton.getAttribute('aria-label'), Strings.itinerary.aria.closeBuilder);
   assert.ok(layout.root.querySelector(`.${bodyClassName}`));
   assert.equal(layout.root.querySelector('.tzg-popup-message'), null);
});


test('Test_MountDismissablePopup_TestMissingArgs_ExpectNoOpClosers', () => {
   const result = ItineraryPanelFragment.mountDismissablePopup({});

   result.close();
   result.dismiss();
});


test('Test_MountDismissablePopup_TestOverlayClick_ExpectDismiss', () => {
   const dismissals = [];
   const focusEl = document.createElement('button');
   const focusCalls = [];
   focusEl.focus = () => {
      focusCalls.push(true);
   };
   const root = document.createElement('div');
   const overlay = document.createElement('div');
   overlay.className = 'itin-overlay';
   root.appendChild(overlay);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      initialFocusEl: focusEl,
      onDismiss: () => {
         dismissals.push(true);
      },
   });
   overlay.listeners.click({ target: root });
   overlay.listeners.click({ target: overlay });
   mounted.close();
   mounted.dismiss();

   assert.equal(document.body.children.includes?.(root) || document.body.contains?.(root), true);
   assert.deepEqual(focusCalls, [true]);
   assert.deepEqual(dismissals, [true]);
   assert.equal(Boolean(root.parentElement), false);
});


test('Test_MountDismissablePopup_TestEscape_ExpectDismiss', () => {
   const dismissals = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;
   let keyHandler = null;

   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         keyHandler = handler;
      }
   };
   document.removeEventListener = () => {};

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      document.removeEventListener = originalRemove;
   });

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      onDismiss: () => {
         dismissals.push('escape');
      },
   });
   keyHandler?.({ key: 'Escape', preventDefault() {} });
   mounted.close();

   assert.ok(dismissals.includes('escape'));
});


test('Test_MountDismissablePopup_TestEscapeWithStackedPopup_ExpectOnlyTopPopupDismissed', () => {
   const dismissals = [];
   const capture = _captureKeydownHandlers();

   using cleanup = deferCleanup(() => {
      capture.restore();
   });

   const outer = _mountPopup(() => {
      dismissals.push('outer');
   });
   const inner = _mountPopup(() => {
      dismissals.push('inner');
   });
   const pressEscape = () => {
      capture.handlers.forEach((handler) => {
         handler({ key: 'Escape', preventDefault() {} });
      });
   };

   pressEscape();
   const dismissalsAfterFirstEscape = [...dismissals];
   pressEscape();
   outer.close();
   inner.close();

   assert.deepEqual(dismissalsAfterFirstEscape, ['inner']);
   assert.deepEqual(dismissals, ['inner', 'outer']);
});


test('Test_MountDismissablePopup_TestEscapeWithOpenPicker_ExpectPickerClosedOnly', () => {
   const dismissals = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');
   const calendar = document.createElement('div');
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;
   const removed = [];
   let keyHandler = null;
   let addedCapture = null;

   calendar.className = 'flatpickr-calendar open';
   document.body.appendChild(calendar);
   document.addEventListener = (type, handler, capture) => {
      if (type === 'keydown') {
         keyHandler = handler;
         addedCapture = capture;
      }
   };
   document.removeEventListener = (type, handler, capture) => {
      if (type === 'keydown') {
         removed.push(capture);
      }
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      document.removeEventListener = originalRemove;
   });

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      onDismiss: () => {
         dismissals.push('escape');
      },
   });
   keyHandler?.({ key: 'Escape', preventDefault() {} });
   const dismissalsWhilePickerOpen = [...dismissals];
   calendar.classList.remove('open');
   keyHandler?.({ key: 'Escape', preventDefault() {} });
   mounted.close();

   assert.equal(addedCapture, true);
   assert.deepEqual(dismissalsWhilePickerOpen, []);
   assert.deepEqual(dismissals, ['escape']);
   assert.deepEqual(removed, [true]);
});


test('Test_MountDismissablePopup_TestDismissFlagsOff_ExpectNoOverlayOrEscape', () => {
   const dismissals = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');
   const originalAdd = document.addEventListener;
   let keyHandler = null;

   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         keyHandler = handler;
      }
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
   });

   ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      dismissOnOverlayClick: false,
      dismissOnEscape: false,
      onDismiss: () => {
         dismissals.push(true);
      },
   });
   keyHandler?.({ key: 'Escape', preventDefault() {} });

   assert.equal(overlay.listeners.click, undefined);
   assert.deepEqual(dismissals, []);
});


test('Test_CreateItineraryPopupLayout_TestJoinClassNames_ExpectPopupBuilder', () => {
   const originalJoin = ItineraryPanelPopupBuilder.joinClassNames;
   const originalButton = ItineraryPanelPopupBuilder.createPopupButton;
   const joins = [];
   const popupClassName = 'extra';

   ItineraryPanelPopupBuilder.joinClassNames = (...args) => {
      joins.push(args);
      return args.filter(Boolean).join(' ');
   };
   ItineraryPanelPopupBuilder.createPopupButton = (config) => {
      const button = document.createElement('button');
      button.textContent = config.label;
      return button;
   };

   using cleanup = deferCleanup(() => {
      ItineraryPanelPopupBuilder.joinClassNames = originalJoin;
      ItineraryPanelPopupBuilder.createPopupButton = originalButton;
   });

   ItineraryPanelFragment.createItineraryPopupLayout({
      popupClassName,
      actionsClassName: 'actions-extra',
      actionButtons: [{ key: 'ok', label: 'OK' }],
   });

   assert.ok(joins.some((args) => args.includes('tzg-popup')));
});


test('Test_MountDismissablePopup_TestClose_ExpectOpenerFocused', () => {
   const opener = document.createElement('button');
   const focused = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   opener.focus = () => {
      focused.push(opener);
   };
   document.body.appendChild(opener);
   document.activeElement = opener;

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();

   assert.deepEqual(focused, [opener]);
});


test('Test_MountDismissablePopup_TestCloseDetachedOpener_ExpectNoFocus', () => {
   const opener = document.createElement('button');
   const focused = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   opener.focus = () => {
      focused.push(opener);
   };
   document.activeElement = opener;

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();

   assert.deepEqual(focused, []);
});


test('Test_MountDismissablePopup_TestCloseWithRequestedPanelKey_ExpectNoFocusOnOpenerOrHeading', () => {
   const opener = document.createElement('button');
   const heading = document.createElement('h2');
   const panel = document.querySelector('.itinerary-panel');
   const openerFocused = [];
   const headingFocused = [];
   const blurred = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   opener.focus = () => {
      openerFocused.push(opener);
   };
   opener.blur = () => {
      blurred.push(opener);
   };
   heading.focus = () => {
      headingFocused.push(heading);
   };
   heading.className = 'side-panel-title';
   panel.appendChild(heading);
   document.body.appendChild(opener);
   document.activeElement = opener;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();

   assert.deepEqual(openerFocused, []);
   assert.deepEqual(headingFocused, []);
   assert.deepEqual(blurred, [opener]);
   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
   ItineraryPanelFocus.clear();
});


test('Test_MountDismissablePopup_TestCloseWithRequestedKeyAndBodyFocus_ExpectNoBlur', () => {
   const blurred = [];
   const originalBlur = document.body.blur;
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   document.body.blur = () => {
      blurred.push(document.body);
   };
   document.activeElement = document.body;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();
   document.body.blur = originalBlur;

   assert.deepEqual(blurred, []);
   ItineraryPanelFocus.clear();
});


test('Test_MountDismissablePopup_TestCloseWithRequestedKeyAndDocumentElement_ExpectNoBlur', () => {
   const documentElement = document.createElement('html');
   const blurred = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   documentElement.blur = () => {
      blurred.push(documentElement);
   };
   document.documentElement = documentElement;
   document.activeElement = documentElement;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();
   delete document.documentElement;

   assert.deepEqual(blurred, []);
   ItineraryPanelFocus.clear();
});


test('Test_MountDismissablePopup_TestCloseWithRequestedKeyAndMissingBlur_ExpectNoThrow', () => {
   const active = document.createElement('button');
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   active.blur = undefined;
   document.body.appendChild(active);
   document.activeElement = active;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
   ItineraryPanelFocus.clear();
});


test('Test_MountDismissablePopup_TestCloseWithRequestedKeyAndNoActive_ExpectNoThrow', () => {
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   document.activeElement = null;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
   });

   mounted.close();

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
   ItineraryPanelFocus.clear();
});


test('Test_CreateItineraryPopupLayout_TestCardAndBodyClassNames_ExpectReplacedDefaults', () => {
   const cardClassName = 'custom-card';
   const bodyClassName = 'custom-body';

   const layout = ItineraryPanelFragment.createItineraryPopupLayout({
      cardClassName,
      bodyClassName,
      title: 'Dialog',
      actionButtons: [],
   });
   const card = layout.root.querySelector('.itin-card');
   const body = layout.root.querySelector('.itin-card-body');

   assert.equal(card.className, `itin-card ${cardClassName}`);
   assert.equal(body.className, `itin-card-body ${bodyClassName}`);
});


test('Test_MountDismissablePopup_TestLostOpenerWithHeadingFallback_ExpectHeadingFocused', () => {
   const heading = document.createElement('h2');
   const panel = document.querySelector('.itinerary-panel');
   const headingFocused = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   heading.focus = () => {
      headingFocused.push(heading);
   };
   heading.className = 'side-panel-title';
   panel.appendChild(heading);
   document.activeElement = document.body;

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      restoreFocusToPanelHeading: true,
   });

   mounted.close();

   assert.deepEqual(headingFocused, [heading]);
});


test('Test_MountDismissablePopup_TestLiveOpenerWithHeadingFallback_ExpectOpenerFocused', () => {
   const opener = document.createElement('button');
   const heading = document.createElement('h2');
   const panel = document.querySelector('.itinerary-panel');
   const focused = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   opener.focus = () => {
      focused.push(opener);
   };
   heading.focus = () => {
      focused.push(heading);
   };
   heading.className = 'side-panel-title';
   panel.appendChild(heading);
   document.body.appendChild(opener);
   document.activeElement = opener;

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: document.body,
      root,
      overlay,
      restoreFocusToPanelHeading: true,
   });

   mounted.close();

   assert.deepEqual(focused, [opener]);
});


test('Test_MountDismissablePopup_TestOpenInPanel_ExpectPanelSiblingsInert', () => {
   const panel = document.querySelector('.itinerary-panel');
   const panelContent = document.createElement('div');
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   panel.append(panelContent);
   root.appendChild(overlay);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: panel,
      root,
      overlay,
   });

   assert.equal(panelContent.hasAttribute('inert'), true);
   assert.equal(root.hasAttribute('inert'), false);

   mounted.close();

   assert.equal(panelContent.hasAttribute('inert'), false);
});


test('Test_MountDismissablePopup_TestNestedPopupClosed_ExpectOuterPopupStillModal', () => {
   const panel = document.querySelector('.itinerary-panel');
   const panelContent = document.createElement('div');
   const outerRoot = document.createElement('div');
   const outerOverlay = document.createElement('div');
   const innerRoot = document.createElement('div');
   const innerOverlay = document.createElement('div');

   panel.append(panelContent);
   outerRoot.appendChild(outerOverlay);
   innerRoot.appendChild(innerOverlay);

   const outer = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: panel,
      root: outerRoot,
      overlay: outerOverlay,
   });
   const inner = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: panel,
      root: innerRoot,
      overlay: innerOverlay,
   });

   assert.equal(outerRoot.hasAttribute('inert'), true);

   inner.close();

   assert.equal(outerRoot.hasAttribute('inert'), false);
   assert.equal(innerRoot.parentElement, null);
   assert.equal(panelContent.hasAttribute('inert'), true);

   outer.close();

   assert.equal(panelContent.hasAttribute('inert'), false);
});


test('Test_MountDismissablePopup_TestDismiss_ExpectBackgroundRestoredAndOpenerFocused', () => {
   const panel = document.querySelector('.itinerary-panel');
   const panelContent = document.createElement('button');
   const focused = [];
   const root = document.createElement('div');
   const overlay = document.createElement('div');

   panelContent.focus = () => {
      focused.push(panelContent.hasAttribute('inert'));
   };
   panel.append(panelContent);
   document.body.appendChild(panelContent);
   document.activeElement = panelContent;
   root.appendChild(overlay);

   const mounted = ItineraryPanelFragment.mountDismissablePopup({
      mountEl: panel,
      root,
      overlay,
   });

   mounted.dismiss();

   assert.equal(panelContent.hasAttribute('inert'), false);
   assert.deepEqual(focused, [false]);
});
