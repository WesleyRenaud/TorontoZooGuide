import { ItemRowDescriptionHelper } from './itemRowDescriptionHelper.js';
import { ItemRowHelper } from './itemRowHelper.js';
import { ItineraryPanelFocus } from '../itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { ItemButtonName } from '../../../shared/itemButtonName.js';

export class ItemView {
   static makeItemRow({
      name,
      nameSuffix = '',
      species,
      enclosureName,
      imageSrc,
      metaLines = [],
      alertLine = '',
      alertTone = 'default',
      linkText,
      onLinkClick,
      onNameClick = null,
      nameButtonLabelTemplate,
      rowIdScope,
      rowItemType,
      rowItemKey,
      actionLabel = '',
      onAction = null,
      actionFocusKey = '',
      secondaryActionLabel = '',
      onSecondaryAction = null,
      secondaryActionFocusKey = '',
   }) {
      const row = ItineraryPanelHelper.el('div', 'itin-panel-item');

      const left = ItineraryPanelHelper.el('div', 'itin-panel-item-left');

      if (imageSrc) {
         const thumb = ItineraryPanelHelper.el('div', 'itin-panel-thumb');
         thumb.appendChild(ItineraryPanelHelper.safeImg(imageSrc));
         left.appendChild(thumb);
      }

      const text = ItineraryPanelHelper.el('div', 'itin-panel-text');
      const nameElement = ItemRowHelper.createItemNameElement({
         name,
         nameSuffix,
         species,
         enclosureName,
         onNameClick,
      });
      text.appendChild(nameElement);

      const metaElements = [];

      metaLines.forEach(line => {
         if (!line) return;
         const metaElement = ItineraryPanelHelper.el('div', 'itin-panel-meta', line);
         text.appendChild(metaElement);
         metaElements.push(metaElement);
      });

      ItemRowDescriptionHelper.describeNameWithMeta(
         nameElement,
         metaElements,
         rowIdScope,
         rowItemType,
         rowItemKey
      );
      ItemRowDescriptionHelper.setNameButtonAccessibleName(
         nameElement,
         nameButtonLabelTemplate
      );

      if (alertLine) {
         const alertClass =
            alertTone === 'positive'
               ? 'itin-panel-alert-positive'
               : 'itin-panel-alert';

         text.appendChild(ItineraryPanelHelper.el('div', alertClass, alertLine));
      }

      if (linkText) {
         const link = ItineraryPanelHelper.el('div', 'itin-panel-link', linkText);
         link.addEventListener('click', (e) => {
            e.stopPropagation();
            onLinkClick?.();
         });
         text.appendChild(link);
      }

      left.appendChild(text);
      row.appendChild(left);

      const rowActions = [];

      if (actionLabel && typeof onAction === 'function') {
         rowActions.push({
            label: actionLabel,
            onAction,
            focusKey: actionFocusKey,
         });
      }

      if (secondaryActionLabel && typeof onSecondaryAction === 'function') {
         rowActions.push({
            label: secondaryActionLabel,
            onAction: onSecondaryAction,
            focusKey: secondaryActionFocusKey,
         });
      }

      if (rowActions.length) {
         const itemName = ItemRowHelper.resolveItemName({ name, species });
         const actions = ItineraryPanelHelper.el('div', 'itin-panel-item-actions');

         rowActions.forEach(({ label, onAction: handleAction, focusKey }) => {
            const actionButton = document.createElement('button');

            actionButton.type = 'button';
            actionButton.className = 'itin-panel-item-action-btn';
            actionButton.textContent = label;
            actionButton.setAttribute('aria-label', ItemButtonName.fromLabel(label, itemName));
            ItineraryPanelFocus.assignFocusKey(actionButton, focusKey);
            actionButton.addEventListener('click', (event) => {
               event.stopPropagation();
               handleAction();
            });
            actions.appendChild(actionButton);
         });
         row.appendChild(actions);
      }

      return row;
   }
}
