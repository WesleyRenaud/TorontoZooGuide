import assert from 'node:assert/strict';
import test from 'node:test';

import { ItemRowDescriptionHelper } from '../../../../../scripts/itinerary/panel/components/itemRowDescriptionHelper.js';
import { ScheduleItemSearcher } from '../../../../../scripts/itinerary/panel/scheduleItemSearcher.js';
import { ScheduleItemKind } from '../../../../../scripts/shared/enums/scheduleItemKind.js';
import { FormatString } from '../../../../../scripts/strings/formatString.js';
import { NewTabLink } from '../../../../../scripts/shared/newTabLink.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createNameElementWithButton() {
   const nameElement = document.createElement('div');
   const nameButton = document.createElement('span');
   nameButton.setAttribute('role', 'button');
   nameElement.appendChild(nameButton);
   return { nameElement, nameButton };
}

function _createMetaElement() {
   return document.createElement('div');
}


test('Test_FindNameButton_TestMissingElement_ExpectNull', () => {
   assert.equal(ItemRowDescriptionHelper.findNameButton(null), null);
   assert.equal(ItemRowDescriptionHelper.findNameButton({}), null);
});


test('Test_FindNameButton_TestNameWithButton_ExpectButton', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();

   assert.equal(ItemRowDescriptionHelper.findNameButton(nameElement), nameButton);
});


test('Test_DescribeNameWithMeta_TestMissingNameButton_ExpectNoIds', () => {
   const nameElement = document.createElement('div');
   const metaElement = _createMetaElement();

   ItemRowDescriptionHelper.describeNameWithMeta(nameElement, [metaElement]);

   assert.equal(metaElement.getAttribute('id'), null);
});


test('Test_DescribeNameWithMeta_TestInvalidMetaList_ExpectNoDescribedBy', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();

   ItemRowDescriptionHelper.describeNameWithMeta(nameElement, null);

   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE), null);
});


test('Test_DescribeNameWithMeta_TestEmptyAndNullMeta_ExpectNoDescribedBy', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();

   ItemRowDescriptionHelper.describeNameWithMeta(nameElement, []);
   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE), null);

   ItemRowDescriptionHelper.describeNameWithMeta(nameElement, [null]);
   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE), null);
});


test('Test_DescribeNameWithMeta_TestMetaElements_ExpectUniqueDescribedByIds', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();
   const firstMeta = _createMetaElement();
   const secondMeta = _createMetaElement();

   const scope = ItemRowDescriptionHelper.SCOPE_SCHEDULED;
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const itemKey = 'Tiger||Savanna';

   ItemRowDescriptionHelper.describeNameWithMeta(
      nameElement,
      [firstMeta, null, secondMeta],
      scope,
      itemType,
      itemKey
   );

   const describedBy = nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE);
   const ids = describedBy.split(' ');

   assert.equal(ids.length, 2);
   assert.equal(
      ids[0],
      ItemRowDescriptionHelper.buildMetaElementId(scope, itemType, itemKey, 0)
   );
   assert.equal(
      ids[1],
      ItemRowDescriptionHelper.buildMetaElementId(scope, itemType, itemKey, 1)
   );
   assert.equal(firstMeta.getAttribute('id'), ids[0]);
   assert.equal(secondMeta.getAttribute('id'), ids[1]);
});


test('Test_SetNameButtonAccessibleName_TestMissingButtonOrTemplate_ExpectNoLabel', () => {
   const nameElement = document.createElement('div');
   const { nameElement: named, nameButton } = _createNameElementWithButton();

   ItemRowDescriptionHelper.setNameButtonAccessibleName(nameElement, '{name}, info');
   ItemRowDescriptionHelper.setNameButtonAccessibleName(named, null);
   ItemRowDescriptionHelper.setNameButtonAccessibleName(named, '');

   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.LABEL_ATTRIBUTE), null);
});


test('Test_SetNameButtonAccessibleName_TestEmptyVisibleName_ExpectNoLabel', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();

   ItemRowDescriptionHelper.setNameButtonAccessibleName(
      nameElement,
      `{${ItemRowDescriptionHelper.NAME_TEMPLATE_PARAM}}, info`
   );

   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.LABEL_ATTRIBUTE), null);
});


test('Test_SetNameButtonAccessibleName_TestVisibleName_ExpectFormattedLabel', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();
   const visibleName = 'item-name';
   const labelTemplate = `{${ItemRowDescriptionHelper.NAME_TEMPLATE_PARAM}}, action-label`;
   nameButton.textContent = visibleName;

   ItemRowDescriptionHelper.setNameButtonAccessibleName(nameElement, labelTemplate);

   const accessibleName = nameButton.getAttribute(ItemRowDescriptionHelper.LABEL_ATTRIBUTE);

   assert.equal(
      accessibleName,
      FormatString.formatString(labelTemplate, {
         [ItemRowDescriptionHelper.NAME_TEMPLATE_PARAM]: visibleName,
      })
   );
   assert.equal(accessibleName.startsWith(visibleName), true);
});


test('Test_ToIdToken_TestUnsafeCharacters_ExpectHyphenatedToken', () => {
   const itemKey = 'African Penguin||Africa Savanna';

   assert.equal(ItemRowDescriptionHelper.toIdToken(''), '');
   assert.equal(
      ItemRowDescriptionHelper.toIdToken(itemKey).includes(' '),
      false
   );
   assert.equal(
      ItemRowDescriptionHelper.toIdToken(itemKey),
      ItemRowDescriptionHelper.toIdToken(itemKey)
   );
});


test('Test_ReadItemKey_TestAnimalAndWild_ExpectExistingKeys', () => {
   const animalKey = ItemRowDescriptionHelper.readItemKey(
      ScheduleItemKind.ANIMAL.itemType,
      { species: 'Tiger', exhibit: 'Savanna' }
   );
   const wildKey = ItemRowDescriptionHelper.readItemKey(
      ScheduleItemKind.WILD_ENCOUNTER.itemType,
      { name: 'African Rainforest', start_time: '2:00 PM' }
   );

   assert.equal(
      animalKey,
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.ANIMAL.itemType,
         { species: 'Tiger', exhibit: 'Savanna' }
      )
   );
   assert.equal(
      wildKey,
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.WILD_ENCOUNTER.itemType,
         { name: 'African Rainforest', start_time: '2:00 PM' }
      ).toWire()
   );
});


test('Test_ReadItemKey_TestMissingOrInvalidKey_ExpectEmpty', () => {
   const originalKey = ScheduleItemSearcher.getItineraryItemKey;

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.getItineraryItemKey = originalKey;
   });

   ScheduleItemSearcher.getItineraryItemKey = () => null;
   assert.equal(ItemRowDescriptionHelper.readItemKey('animal', {}), '');

   ScheduleItemSearcher.getItineraryItemKey = () => ({});
   assert.equal(ItemRowDescriptionHelper.readItemKey('animal', {}), '');
});


test('Test_BuildMetaIdPrefix_TestMissingParts_ExpectEmpty', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const itemKey = 'Tiger||Savanna';

   assert.equal(
      ItemRowDescriptionHelper.buildMetaIdPrefix('', itemType, itemKey),
      ''
   );
   assert.equal(
      ItemRowDescriptionHelper.buildMetaIdPrefix(
         ItemRowDescriptionHelper.SCOPE_LIST,
         '',
         itemKey
      ),
      ''
   );
   assert.equal(
      ItemRowDescriptionHelper.buildMetaIdPrefix(
         ItemRowDescriptionHelper.SCOPE_LIST,
         itemType,
         ''
      ),
      ''
   );
});


test('Test_BuildMetaElementId_TestScopeAndKey_ExpectDeterministicIds', () => {
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const itemKey = 'Tiger||Savanna';
   const listId = ItemRowDescriptionHelper.buildMetaElementId(
      ItemRowDescriptionHelper.SCOPE_LIST,
      itemType,
      itemKey,
      0
   );
   const scheduledId = ItemRowDescriptionHelper.buildMetaElementId(
      ItemRowDescriptionHelper.SCOPE_SCHEDULED,
      itemType,
      itemKey,
      0
   );
   const secondLineId = ItemRowDescriptionHelper.buildMetaElementId(
      ItemRowDescriptionHelper.SCOPE_SCHEDULED,
      itemType,
      itemKey,
      1
   );

   assert.equal(listId.startsWith(ItemRowDescriptionHelper.ID_PREFIX), true);
   assert.notEqual(listId, scheduledId);
   assert.notEqual(scheduledId, secondLineId);
   assert.equal(
      ItemRowDescriptionHelper.buildMetaElementId(
         ItemRowDescriptionHelper.SCOPE_LIST,
         itemType,
         itemKey,
         0
      ),
      listId
   );
   assert.equal(
      ItemRowDescriptionHelper.buildMetaElementId(
         ItemRowDescriptionHelper.SCOPE_LIST,
         itemType,
         '',
         0
      ),
      ''
   );
});


test('Test_DescribeNameWithMeta_TestMissingIdParts_ExpectNoIds', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();
   const metaElement = _createMetaElement();

   ItemRowDescriptionHelper.describeNameWithMeta(
      nameElement,
      [metaElement],
      '',
      ScheduleItemKind.ANIMAL.itemType,
      'Tiger||Savanna'
   );

   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE), null);
   assert.equal(metaElement.getAttribute('id'), null);
});


test('Test_DescribeNameWithMeta_TestPrefixWithoutMetaElements_ExpectNoDescribedBy', () => {
   const { nameElement, nameButton } = _createNameElementWithButton();

   ItemRowDescriptionHelper.describeNameWithMeta(
      nameElement,
      [null],
      ItemRowDescriptionHelper.SCOPE_LIST,
      'animal',
      'Tiger||Savanna'
   );

   assert.equal(nameButton.getAttribute(ItemRowDescriptionHelper.DESCRIBED_BY_ATTRIBUTE), null);
});


test('Test_FindNameButton_TestNameWithSpeciesLink_ExpectLink', () => {
   const nameElement = document.createElement('div');
   const nameLink = document.createElement('a');
   nameLink.className = 'species-link';
   nameElement.appendChild(nameLink);

   assert.equal(ItemRowDescriptionHelper.findNameButton(nameElement), nameLink);
});


test('Test_SetNameButtonAccessibleName_TestNewTabLink_ExpectTemplateWithNewTabHint', () => {
   const nameElement = document.createElement('div');
   const nameLink = document.createElement('a');
   const visibleName = 'Conservation Carousel';
   nameLink.className = 'species-link';
   nameLink.target = NewTabLink.TARGET;
   nameLink.textContent = visibleName;
   nameElement.appendChild(nameLink);

   ItemRowDescriptionHelper.setNameButtonAccessibleName(
      nameElement,
      Strings.itinerary.panel.nameButtonInfo
   );

   assert.equal(
      nameLink.getAttribute('aria-label'),
      NewTabLink.withNewTabHint(FormatString.formatString(
         Strings.itinerary.panel.nameButtonInfo,
         { name: visibleName }
      ))
   );
});
