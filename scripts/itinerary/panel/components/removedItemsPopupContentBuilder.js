import { ItemRowDescriptionHelper } from './itemRowDescriptionHelper.js';
import { ItemRowHelper } from './itemRowHelper.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { RemovedItemsPopupKeepButtonStore } from './removedItemsPopupKeepButtonStore.js';
import { ItemButtonName } from '../../../shared/itemButtonName.js';
import { Strings } from '../../../strings.js';

export class RemovedItemsPopupContentBuilder {
   static addAlternativesButton(rowNode, stepKey, onViewAlternatives, removePopupOnly) {
      if (!rowNode) {
         return null;
      }

      const btn = ItineraryPanelHelper.el(
         'button',
         'itin-removed-alt-btn',
         Strings.itinerary.removedItems.viewAlternatives
      );

      btn.type = 'button';
      btn.setAttribute(
         'aria-label',
         ItemButtonName.fromLabel(
            Strings.itinerary.removedItems.viewAlternatives,
            ItemRowHelper.readRowName(rowNode)
         )
      );

      btn.addEventListener('click', (e) => {
         e.preventDefault();
         e.stopPropagation();

         removePopupOnly();
         onViewAlternatives?.(stepKey);
      });

      return btn;
   }

   static addKeepOverrideButton(
      item,
      buildKey,
      onToggleKeep,
      isKeepSelected,
      name
   ) {
      if (!item) {
         return null;
      }

      const key = buildKey(item);

      if (!key) {
         return null;
      }

      const btn = ItineraryPanelHelper.el('button', 'itin-removed-alt-btn itin-removed-keep-btn');

      btn.type = 'button';

      function sync() {
         RemovedItemsPopupKeepButtonStore.applyKeepOverrideButtonState(
            btn,
            RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(isKeepSelected?.(key)),
            name
         );
      }

      btn.addEventListener('click', (e) => {
         e.preventDefault();
         e.stopPropagation();
         onToggleKeep?.(item);
         sync();
      });

      sync();

      return btn;
   }

   static makeSection(title, subtitle, rowNodes = []) {
      const validRows = rowNodes.filter(Boolean);

      if (!validRows.length) {
         return null;
      }

      const section = ItineraryPanelHelper.el('div', 'itin-removed-section');

      section.appendChild(
         ItineraryPanelHelper.el('h3', 'itin-removed-section-title', title)
      );

      if (subtitle) {
         section.appendChild(
            ItineraryPanelHelper.el('div', 'itin-removed-section-subtitle', subtitle)
         );
      }

      const list = ItineraryPanelHelper.el('div', 'itin-removed-list');

      validRows.forEach((node) => {
         list.appendChild(node);
      });

      section.appendChild(list);

      return section;
   }

   static buildSectionRows(
      items,
      rowBuilder,
      stepKey,
      onViewAlternatives,
      removePopupOnly,
      showViewAlternatives = true,
      keepOverride = null
   ) {
      return rowBuilder(items, {
         rowIdScope: ItemRowDescriptionHelper.SCOPE_REMOVED,
      }).map((row, index) => {
         const item = items?.[index];

         if (!showViewAlternatives && !keepOverride) {
            return row;
         }

         row.classList.add('itin-removed-row');

         const actions = ItineraryPanelHelper.el('div', 'itin-removed-row-actions');

         if (showViewAlternatives) {
            const alternativesButton = RemovedItemsPopupContentBuilder.addAlternativesButton(
               row,
               stepKey,
               onViewAlternatives,
               removePopupOnly
            );

            if (alternativesButton) {
               actions.appendChild(alternativesButton);
            }
         }

         if (keepOverride) {
            const keepButton = RemovedItemsPopupContentBuilder.addKeepOverrideButton(
               item,
               keepOverride.buildKey,
               keepOverride.onToggle,
               keepOverride.isSelected,
               ItemRowHelper.readRowName(row)
            );

            if (keepButton) {
               actions.appendChild(keepButton);
            }
         }

         if (actions.children.length > 0) {
            row.appendChild(actions);
         }

         return row;
      });
   }
}
