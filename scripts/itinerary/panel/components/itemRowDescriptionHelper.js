import { ValueNormalizer } from '../../../api/valueNormalizer.js';
import { ScheduleItemSearcher } from '../scheduleItemSearcher.js';
import { NewTabLink } from '../../../shared/newTabLink.js';
import { FormatString } from '../../../strings/formatString.js';

export class ItemRowDescriptionHelper {
   static ID_PREFIX = 'itin-panel-item-meta-';
   static NAME_BUTTON_SELECTOR = '[role="button"]';
   static NAME_LINK_SELECTOR = '.species-link';
   static DESCRIBED_BY_ATTRIBUTE = 'aria-describedby';
   static LABEL_ATTRIBUTE = 'aria-label';
   static NAME_TEMPLATE_PARAM = 'name';
   static NON_ID_CHARACTERS = /[^A-Za-z0-9]+/g;
   static EDGE_HYPHENS = /^-+|-+$/g;
   static SCOPE_LIST = 'list';
   static SCOPE_SCHEDULED = 'scheduled';
   static SCOPE_UNSCHEDULED = 'unscheduled';
   static SCOPE_TIMELINE = 'timeline';
   static SCOPE_REMOVED = 'removed';

   static toIdToken(value) {
      const text = ValueNormalizer.asTrimmedString(value);

      if (!text) {
         return '';
      }

      return text
         .replace(ItemRowDescriptionHelper.NON_ID_CHARACTERS, '-')
         .replace(ItemRowDescriptionHelper.EDGE_HYPHENS, '');
   }

   static readItemKey(itemType, item) {
      const itemKey = ScheduleItemSearcher.getItineraryItemKey(itemType, item);

      if (typeof itemKey === 'string') {
         return ValueNormalizer.asTrimmedString(itemKey);
      }

      if (!itemKey) {
         return '';
      }

      if (typeof itemKey.toWire !== 'function') {
         return '';
      }

      return ValueNormalizer.asTrimmedString(itemKey.toWire());
   }

   static buildMetaIdPrefix(scope, itemType, itemKey) {
      const scopeToken = ItemRowDescriptionHelper.toIdToken(scope);
      const typeToken = ItemRowDescriptionHelper.toIdToken(itemType);
      const keyToken = ItemRowDescriptionHelper.toIdToken(itemKey);

      if (!scopeToken) {
         return '';
      }

      if (!typeToken) {
         return '';
      }

      if (!keyToken) {
         return '';
      }

      return `${ItemRowDescriptionHelper.ID_PREFIX}${scopeToken}-${typeToken}-${keyToken}`;
   }

   static buildMetaElementId(scope, itemType, itemKey, index) {
      const prefix = ItemRowDescriptionHelper.buildMetaIdPrefix(scope, itemType, itemKey);

      if (!prefix) {
         return '';
      }

      return `${prefix}-${index}`;
   }

   static findNameButton(nameElement) {
      if (!nameElement) {
         return null;
      }

      if (typeof nameElement.querySelector !== 'function') {
         return null;
      }

      const nameButton = nameElement.querySelector(ItemRowDescriptionHelper.NAME_BUTTON_SELECTOR);

      if (nameButton) {
         return nameButton;
      }

      return nameElement.querySelector(ItemRowDescriptionHelper.NAME_LINK_SELECTOR);
   }

   static setNameButtonAccessibleName(nameElement, labelTemplate) {
      const nameButton = ItemRowDescriptionHelper.findNameButton(nameElement);

      if (!nameButton) {
         return;
      }

      if (typeof labelTemplate !== 'string') {
         return;
      }

      if (!labelTemplate) {
         return;
      }

      const visibleName = ValueNormalizer.asTrimmedString(nameButton.textContent);

      if (!visibleName) {
         return;
      }

      const accessibleName = FormatString.formatString(labelTemplate, {
         [ItemRowDescriptionHelper.NAME_TEMPLATE_PARAM]: visibleName,
      });

      if (nameButton.target === NewTabLink.TARGET) {
         nameButton.setAttribute(
            ItemRowDescriptionHelper.LABEL_ATTRIBUTE,
            NewTabLink.withNewTabHint(accessibleName)
         );
         return;
      }

      nameButton.setAttribute(ItemRowDescriptionHelper.LABEL_ATTRIBUTE, accessibleName);
   }

   static describeNameWithMeta(nameElement, metaElements, scope, itemType, itemKey) {
      const nameButton = ItemRowDescriptionHelper.findNameButton(nameElement);

      if (!nameButton) {
         return;
      }

      if (!Array.isArray(metaElements)) {
         return;
      }

      const prefix = ItemRowDescriptionHelper.buildMetaIdPrefix(scope, itemType, itemKey);

      if (!prefix) {
         return;
      }

      const descriptionIds = [];
      let metaIndex = 0;

      for (const metaElement of metaElements) {
         if (!metaElement) {
            continue;
         }

         const id = `${prefix}-${metaIndex}`;
         metaElement.setAttribute('id', id);
         descriptionIds.push(id);
         metaIndex += 1;
      }

      if (descriptionIds.length === 0) {
         return;
      }

      nameButton.setAttribute(
         ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE,
         descriptionIds.join(' ')
      );
   }
}
