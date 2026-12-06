import assert from 'node:assert/strict';
import test from 'node:test';

import { ItemRowDescriptionHelper } from '../../../../../scripts/itinerary/panel/components/itemRowDescriptionHelper.js';
import { ItemRowHelper } from '../../../../../scripts/itinerary/panel/components/itemRowHelper.js';
import { ItemView } from '../../../../../scripts/itinerary/panel/components/itemView.js';
import { ItineraryPanelFocus } from '../../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../../../../../scripts/itinerary/panel/itineraryPanelHelper.js';
import { ItemButtonName } from '../../../../../scripts/shared/itemButtonName.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { FormatString } from '../../../../../scripts/strings/formatString.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_MakeItemRow_TestContentAndActions_ExpectRow', () => {
   const originalName = ItemRowHelper.createItemNameElement;
   const originalSafeImg = ItineraryPanelHelper.safeImg;
   const species = 'African Lion';
   const imageSrc = 'lion.jpg';
   const region = 'Africa';
   const enclosure = 'Savanna';
   const alertLine = 'Low visibility';
   const linkClicks = [];
   const actions = [];
   const removeLabel = 'remove';
   const keepLabel = 'keep';

   ItemRowHelper.createItemNameElement = () => {
      const el = document.createElement('div');
      el.className = 'itin-panel-name';
      el.textContent = species;
      return el;
   };
   ItineraryPanelHelper.safeImg = (src) => {
      const img = document.createElement('img');
      img.src = src;
      return img;
   };

   using cleanup = deferCleanup(() => {
      ItemRowHelper.createItemNameElement = originalName;
      ItineraryPanelHelper.safeImg = originalSafeImg;
   });

   const row = ItemView.makeItemRow({
      name: species,
      imageSrc,
      metaLines: [region, '', enclosure],
      alertLine,
      alertTone: 'default',
      linkText: 'Details',
      onLinkClick: () => linkClicks.push(true),
      actionLabel: 'Remove',
      onAction: () => actions.push(removeLabel),
      secondaryActionLabel: 'Keep',
      onSecondaryAction: () => actions.push(keepLabel),
   });
   const link = row.children.at(Position.FIRST).children
      .find((child) => child.classList?.contains('itin-panel-text'))
      ?.children
      .find((child) => child.classList?.contains('itin-panel-link'));
   link.listeners.click({ stopPropagation() {} });
   const actionButtons = row.children
      .find((child) => child.classList?.contains('itin-panel-item-actions'))
      ?.children ?? [];
   actionButtons.at(Position.FIRST).listeners.click({ stopPropagation() {} });
   actionButtons.at(Position.SECOND).listeners.click({ stopPropagation() {} });

   assert.ok(row.classList.contains('itin-panel-item'));
   assert.ok(row.querySelector('.itin-panel-thumb'));
   assert.match(row.textContent, new RegExp(region));
   assert.match(row.textContent, new RegExp(enclosure));
   assert.match(row.textContent, new RegExp(alertLine));
   assert.deepEqual(linkClicks, [true]);
   assert.equal(actionButtons.length, 2);
   assert.deepEqual(actions, [removeLabel, keepLabel]);
});


test('Test_MakeItemRow_TestPositiveAlert_ExpectPositiveClass', () => {
   const originalName = ItemRowHelper.createItemNameElement;
   const originalSafeImg = ItineraryPanelHelper.safeImg;
   const species = 'Amur Tiger';
   const alertLine = 'Improved';
   const alertTone = 'positive';

   ItemRowHelper.createItemNameElement = () => {
      const el = document.createElement('div');
      el.className = 'itin-panel-name';
      el.textContent = species;
      return el;
   };
   ItineraryPanelHelper.safeImg = (src) => {
      const img = document.createElement('img');
      img.src = src;
      return img;
   };

   using cleanup = deferCleanup(() => {
      ItemRowHelper.createItemNameElement = originalName;
      ItineraryPanelHelper.safeImg = originalSafeImg;
   });

   const row = ItemView.makeItemRow({
      name: species,
      alertLine,
      alertTone,
   });
   const hasPositiveAlert = row.children.at(Position.FIRST).children
      .find((child) => child.classList?.contains('itin-panel-text'))
      ?.children
      .some((child) => child.classList?.contains(`itin-panel-alert-${alertTone}`));

   assert.ok(hasPositiveAlert);
});


test('Test_MakeItemRow_TestActionFocusKey_ExpectAssignedOnButton', () => {
   const focusKey = 'remove:item:one';
   const row = ItemView.makeItemRow({
      name: 'item-one',
      actionLabel: 'action-label',
      onAction: () => {},
      actionFocusKey: focusKey,
   });
   const button = row.querySelector('.itin-panel-item-action-btn');

   assert.equal(button.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR), focusKey);
});


test('Test_MakeItemRow_TestActions_ExpectAriaWithItemName', () => {
   const name = 'African Lion';
   const actionLabel = 'Remove';
   const secondaryActionLabel = 'Unschedule';
   const row = ItemView.makeItemRow({
      name,
      actionLabel,
      onAction: () => {},
      secondaryActionLabel,
      onSecondaryAction: () => {},
   });
   const buttons = row.querySelectorAll('.itin-panel-item-action-btn');

   assert.deepEqual(
      buttons.map((button) => button.getAttribute('aria-label')),
      [
         ItemButtonName.fromLabel(actionLabel, name),
         ItemButtonName.fromLabel(secondaryActionLabel, name),
      ]
   );
});


test('Test_MakeItemRow_TestSpeciesAction_ExpectAriaWithSpecies', () => {
   const species = 'African Lion';
   const actionLabel = 'Remove';
   const row = ItemView.makeItemRow({
      species,
      enclosureName: 'African Savanna',
      actionLabel,
      onAction: () => {},
   });
   const button = row.querySelector('.itin-panel-item-action-btn');

   assert.equal(button.getAttribute('aria-label'), ItemButtonName.fromLabel(actionLabel, species));
});


test('Test_MakeItemRow_TestSecondaryActionFocusKey_ExpectAssignedOnSecondaryButton', () => {
   const focusKey = 'remove:item:two';
   const row = ItemView.makeItemRow({
      name: 'item-two',
      actionLabel: 'action-one',
      onAction: () => {},
      secondaryActionLabel: 'action-two',
      onSecondaryAction: () => {},
      secondaryActionFocusKey: focusKey,
   });
   const buttons = row.querySelector('.itin-panel-item-actions').children;

   assert.equal(buttons[0].getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR), null);
   assert.equal(buttons[1].getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR), focusKey);
});


test('Test_MakeItemRow_TestNameButtonWithMetaLines_ExpectDescribedByMetaIds', () => {
   const exhibitLine = 'exhibit-line';
   const timeLine = 'time-line';
   const rowIdScope = ItemRowDescriptionHelper.SCOPE_SCHEDULED;
   const rowItemType = 'animal';
   const rowItemKey = 'item-one||exhibit';
   const row = ItemView.makeItemRow({
      name: 'item-name',
      metaLines: [exhibitLine, '', timeLine],
      onNameClick: () => {},
      rowIdScope,
      rowItemType,
      rowItemKey,
   });
   const nameButton = row.querySelector('[role="button"]');
   const metaElements = [...row.querySelectorAll('.itin-panel-meta')];
   const describedBy = nameButton.getAttribute('aria-describedby');
   const ids = describedBy.split(' ');

   assert.equal(metaElements.length, 2);
   assert.equal(ids.length, 2);
   assert.equal(
      ids[0],
      ItemRowDescriptionHelper.buildMetaElementId(rowIdScope, rowItemType, rowItemKey, 0)
   );
   assert.equal(
      ids[1],
      ItemRowDescriptionHelper.buildMetaElementId(rowIdScope, rowItemType, rowItemKey, 1)
   );
   assert.equal(metaElements[0].getAttribute('id'), ids[0]);
   assert.equal(metaElements[1].getAttribute('id'), ids[1]);
   assert.equal(metaElements[0].textContent, exhibitLine);
   assert.equal(metaElements[1].textContent, timeLine);
});


test('Test_MakeItemRow_TestNameButtonWithoutMeta_ExpectNoDescribedBy', () => {
   const row = ItemView.makeItemRow({
      name: 'item-name',
      onNameClick: () => {},
   });
   const nameButton = row.querySelector('[role="button"]');

   assert.equal(nameButton.getAttribute('aria-describedby'), null);
});


test('Test_MakeItemRow_TestPlainNameWithMeta_ExpectNoDescribedByIds', () => {
   const row = ItemView.makeItemRow({
      name: 'plain-name',
      metaLines: ['exhibit-line'],
   });
   const nameButton = row.querySelector('[role="button"]');
   const metaElement = row.querySelector('.itin-panel-meta');

   assert.equal(nameButton, null);
   assert.equal(metaElement.getAttribute('id'), null);
});


test('Test_MakeItemRow_TestMultipleRows_ExpectUniqueMetaIds', () => {
   const firstRow = ItemView.makeItemRow({
      name: 'first-item',
      metaLines: ['first-meta'],
      onNameClick: () => {},
      rowIdScope: ItemRowDescriptionHelper.SCOPE_LIST,
      rowItemType: 'animal',
      rowItemKey: 'first-item||exhibit',
   });
   const secondRow = ItemView.makeItemRow({
      name: 'second-item',
      metaLines: ['second-meta'],
      onNameClick: () => {},
      rowIdScope: ItemRowDescriptionHelper.SCOPE_SCHEDULED,
      rowItemType: 'animal',
      rowItemKey: 'first-item||exhibit',
   });
   const firstId = firstRow.querySelector('.itin-panel-meta').getAttribute('id');
   const secondId = secondRow.querySelector('.itin-panel-meta').getAttribute('id');

   assert.notEqual(firstId, secondId);
   assert.equal(
      firstRow.querySelector('[role="button"]').getAttribute('aria-describedby'),
      firstId
   );
   assert.equal(
      secondRow.querySelector('[role="button"]').getAttribute('aria-describedby'),
      secondId
   );
});


test('Test_MakeItemRow_TestSpeciesInfoNameTemplate_ExpectAccessibleNameFromKey', () => {
   const itemName = 'item-name';
   const exhibitLine = 'exhibit-line';
   const row = ItemView.makeItemRow({
      name: itemName,
      metaLines: [exhibitLine],
      onNameClick: () => {},
      nameButtonLabelTemplate: Strings.itinerary.panel.nameButtonSpeciesInfo,
      rowIdScope: ItemRowDescriptionHelper.SCOPE_SCHEDULED,
      rowItemType: 'animal',
      rowItemKey: 'item-name||exhibit',
   });
   const nameButton = row.querySelector('[role="button"]');
   const visibleName = nameButton.textContent.trim();
   const accessibleName = nameButton.getAttribute('aria-label');
   const expectedName = FormatString.formatString(
      Strings.itinerary.panel.nameButtonSpeciesInfo,
      { name: visibleName }
   );

   assert.equal(visibleName, itemName);
   assert.equal(accessibleName, expectedName);
   assert.equal(accessibleName.startsWith(visibleName), true);
   assert.ok(nameButton.getAttribute('aria-describedby'));
});


test('Test_MakeItemRow_TestInfoNameTemplate_ExpectAccessibleNameFromKey', () => {
   const itemName = 'attraction-name';
   const row = ItemView.makeItemRow({
      name: itemName,
      metaLines: ['location-line'],
      onNameClick: () => {},
      nameButtonLabelTemplate: Strings.itinerary.panel.nameButtonInfo,
   });
   const nameButton = row.querySelector('[role="button"]');
   const visibleName = nameButton.textContent.trim();
   const accessibleName = nameButton.getAttribute('aria-label');

   assert.equal(visibleName, itemName);
   assert.equal(
      accessibleName,
      FormatString.formatString(Strings.itinerary.panel.nameButtonInfo, { name: visibleName })
   );
   assert.equal(accessibleName.startsWith(visibleName), true);
});
