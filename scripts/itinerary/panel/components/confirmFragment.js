import { ConfirmPopupHelper } from './confirmPopupHelper.js';
import { ItineraryPanelFragment } from './itineraryPanelFragment.js';
import { Strings } from '../../../strings.js';

export class ConfirmFragment {
   static resolveDismissHandler(onDismiss, onCancel) {
      if (onDismiss) {
         return onDismiss;
      }

      return onCancel;
   }

   static showItineraryConfirmPopup({
      title = Strings.common.headsUp,
      message = '',
      bodyContent = null,
      confirmText = Strings.itinerary.actions.confirm,
      cancelText = Strings.itinerary.actions.cancel,
      doNotShowAgainLabel = null,
      mountEl = ItineraryPanelFragment.getItineraryOverlayMountEl() ?? document.body,
      onConfirm,
      onCancel,
      onDismiss,
   } = {}) {
      const existingPopup = document.querySelector('.tzg-popup.tzg-confirm');
      existingPopup?.__tzgPopupCleanup?.();
      existingPopup?.remove();

      const confirmBody = bodyContent
         ? { body: bodyContent }
         : ConfirmPopupHelper.createConfirmPopupBody(message, doNotShowAgainLabel);

      const {
         root,
         overlay,
         buttonEls,
      } = ItineraryPanelFragment.createItineraryPopupLayout({
         popupClassName: 'tzg-confirm',
         title,
         bodyContent: confirmBody.body ?? confirmBody,
         actionsClassName: 'tzg-popup-actions',
         actionButtons: [
            {
               key: 'cancel',
               className: 'itin-prev tzg-popup-cancel',
               text: cancelText,
            },
            {
               key: 'confirm',
               className: 'itin-next tzg-popup-confirm',
               text: confirmText,
            },
         ],
      });

      const { close } = ItineraryPanelFragment.mountDismissablePopup({
         mountEl,
         root,
         overlay,
         initialFocusEl: buttonEls.confirm,
         onDismiss: ConfirmFragment.resolveDismissHandler(onDismiss, onCancel),
      });

      buttonEls.cancel?.addEventListener('click', () => {
         close();

         if (onCancel) {
            onCancel();
         }
      });
      buttonEls.confirm?.addEventListener('click', () => {
         onConfirm?.({
            doNotShowAgain: Boolean(confirmBody.checkbox?.checked),
         });
         close();
      });
   }
}
