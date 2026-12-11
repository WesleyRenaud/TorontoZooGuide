import { FlatpickrActivationBinder } from '../../../datePickers/flatpickrActivationBinder.js';
import { ItineraryPanelFocus } from '../itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { ItineraryPanelPopupBuilder } from './itineraryPanelPopupBuilder.js';
import { OverlayBackgroundInert } from '../../../overlays/overlayBackgroundInert.js';
import { Strings } from '../../../strings.js';

export class ItineraryPanelFragment {
   static openPopupRoots = [];

   static getItineraryOverlayMountEl() {
      return document.getElementById('itineraryFlow')
         ?? document.querySelector('.map-container');

   }

   static getItineraryPanelMountEl() {
      return document.querySelector('.itinerary-panel');

   }

   static getItineraryConfirmationMountEl() {
      const overlayMountEl = document.getElementById('itineraryFlow');

      if (overlayMountEl) {
         for (const child of overlayMountEl.children) {
            if (child.classList.contains('itin-overlay')) {
               return overlayMountEl;
            }
         }
      }

      return ItineraryPanelFragment.getItineraryPanelMountEl();

   }

   static createItineraryPopupLayout({
      popupClassName = '',
      cardClassName = 'tzg-popup-card',
      bodyClassName = 'tzg-popup-body',
      title = Strings.common.headsUp,
      message = '',
      bodyContent = null,
      actionsClassName = '',
      actionButtons = [],
      showCloseButton = false,
      closeAriaLabel = Strings.itinerary.aria.closeBuilder,
   } = {}) {
      const root = ItineraryPanelHelper.el('div', ItineraryPanelPopupBuilder.joinClassNames('tzg-popup', popupClassName));
      const overlay = ItineraryPanelHelper.el('div', 'itin-overlay');

      const card = ItineraryPanelHelper.el(
         'section',
         ItineraryPanelPopupBuilder.joinClassNames('itin-card', cardClassName)
      );
      card.setAttribute('role', 'dialog');
      card.setAttribute('aria-modal', 'true');
      card.setAttribute('aria-label', title);

      const topbar = ItineraryPanelHelper.el(
         'div',
         showCloseButton
            ? 'itin-card-topbar itin-card-topbar-with-close'
            : 'itin-card-topbar'
      );
      topbar.appendChild(
         ItineraryPanelHelper.el('h2', 'itin-top-title', title)
      );

      const closeButton = showCloseButton
         ? ItineraryPanelHelper.el('button', 'itin-close', Strings.common.closeSymbol)
         : null;

      if (closeButton) {
         closeButton.type = 'button';
         closeButton.setAttribute('aria-label', closeAriaLabel);
         topbar.appendChild(closeButton);
      }

      const body = ItineraryPanelHelper.el(
         'div',
         ItineraryPanelPopupBuilder.joinClassNames('itin-card-body', bodyClassName)
      );

      if (bodyContent) {
         body.appendChild(bodyContent);
      }
      else {
         body.appendChild(
            ItineraryPanelHelper.el('div', 'tzg-popup-message', message)
         );
      }

      const actions = ItineraryPanelHelper.el('div', 'itin-card-actions');
      const actionsRight = ItineraryPanelHelper.el(
         'div',
         ItineraryPanelPopupBuilder.joinClassNames('itin-actions-right', actionsClassName)
      );

      const buttonEls = {};

      actionButtons.forEach((buttonConfig) => {
         const buttonEl = ItineraryPanelPopupBuilder.createPopupButton(buttonConfig);

         if (buttonConfig?.key) {
            buttonEls[buttonConfig.key] = buttonEl;
         }

         actionsRight.appendChild(buttonEl);
      });

      actions.appendChild(actionsRight);
      card.append(topbar, body, actions);
      overlay.appendChild(card);
      root.appendChild(overlay);

      return {
         root,
         overlay,
         buttonEls,
         closeButton,
      };

   }

   static mountDismissablePopup({
      mountEl = document.body,
      root,
      overlay,
      initialFocusEl = null,
      onDismiss = null,
      dismissOnOverlayClick = true,
      dismissOnEscape = true,
      restoreFocusToPanelHeading = false,
   } = {}) {
      if (!mountEl || !root || !overlay) {
         return {
            close() {},
            dismiss() {},
         };
      }

      const opener = document.activeElement;
      const backgroundInert = new OverlayBackgroundInert();

      function blurActiveElement() {
         const active = document.activeElement;

         if (!active) {
            return;
         }

         if (active === document.body || active === document.documentElement) {
            return;
         }

         if (typeof active.blur !== 'function') {
            return;
         }

         active.blur();
      }

      function restoreOpener() {
         if (!opener) {
            return;
         }

         if (!document.body || !document.body.contains(opener)) {
            return;
         }

         opener.focus();
      }

      function restoreFocus() {
         if (restoreFocusToPanelHeading && ItineraryPanelFocus.isLostFocus(opener)) {
            ItineraryPanelFocus.focusPanelHeading();
            return;
         }

         restoreOpener();
      }

      let isClosed = false;

      function cleanup() {
         if (isClosed) {
            return false;
         }

         isClosed = true;
         document.removeEventListener('keydown', onKeyDown, true);
         ItineraryPanelFragment.openPopupRoots = ItineraryPanelFragment.openPopupRoots.filter(
            (popupRoot) => popupRoot !== root
         );
         backgroundInert.restoreBackground();

         if (root.__tzgPopupCleanup === close) {
            delete root.__tzgPopupCleanup;
         }

         if (ItineraryPanelFocus.requestedKey) {
            blurActiveElement();
            root.remove();
            return true;
         }

         root.remove();
         restoreFocus();
         return true;
      }

      function close() {
         cleanup();
      }

      function dismiss() {
         if (!cleanup()) {
            return;
         }

         onDismiss?.();
      }

      function onKeyDown(event) {
         if (!dismissOnEscape || event.key !== 'Escape') {
            return;
         }

         if (ItineraryPanelFragment.openPopupRoots.at(-1) !== root) {
            return;
         }

         if (FlatpickrActivationBinder.hasOpenPicker()) {
            return;
         }

         event.preventDefault();
         dismiss();
      }

      if (dismissOnOverlayClick) {
         overlay.addEventListener('click', (event) => {
            if (event.target === overlay) {
               dismiss();
            }
         });
      }

      root.__tzgPopupCleanup = close;

      mountEl.appendChild(root);
      ItineraryPanelFragment.openPopupRoots.push(root);
      backgroundInert.markBackgroundInert(root);
      document.addEventListener('keydown', onKeyDown, true);

      requestAnimationFrame(() => {
         initialFocusEl?.focus?.();
      });

      return {
         close,
         dismiss,
      };
   }
}
