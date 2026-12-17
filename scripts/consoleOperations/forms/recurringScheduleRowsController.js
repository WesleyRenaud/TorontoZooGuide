import { RecurringScheduleBuilder } from './recurringScheduleBuilder.js';
import { RecurringScheduleRowsBuilder } from './recurringScheduleRowsBuilder.js';

export class RecurringScheduleRowsController {
   static createRecurringScheduleRowsController({
      rowsEl,
      addRowButtonEl,
      rowIdPrefix,
      timeLabel,
   } = {}) {
      let nextRowIndex = 0;
      const rowControllers = [];

      function readRowValues(rowController) {
         const row = {
            time: rowController.timeInputEl.value,
         };

         RecurringScheduleBuilder.RECURRING_SCHEDULE_WEEKDAY_KEYS.forEach((dayKey) => {
            row[dayKey] = Boolean(rowController.dayInputEls[dayKey]?.checked);
         });

         return RecurringScheduleBuilder.normalizeRecurringScheduleRow(row);
      }

      function render() {
         if (!rowsEl) {
            return;
         }

         rowsEl.replaceChildren();

         rowControllers.forEach((rowController) => {
            rowsEl.appendChild(rowController.rowEl);
         });
      }

      function focusRowAfterRemoval(removedIndex) {
         const previousRowController = rowControllers[removedIndex - 1];

         if (previousRowController.removeButtonEl) {
            previousRowController.removeButtonEl.focus();
            return;
         }

         const nextRowController = rowControllers[removedIndex];

         if (nextRowController) {
            nextRowController.removeButtonEl.focus();
            return;
         }

         previousRowController.timeInputEl.focus();
      }

      function removeRow(rowController) {
         const rowIndex = rowControllers.indexOf(rowController);

         if (rowIndex <= 0) {
            return;
         }

         const removedRowHadFocus = rowController.rowEl.contains(document.activeElement);

         rowControllers.splice(rowIndex, 1);
         render();

         if (removedRowHadFocus) {
            focusRowAfterRemoval(rowIndex);
         }
      }

      function addRow(initialRow = {}) {
         const rowController = RecurringScheduleRowsBuilder.createScheduleRow({
            rowIdPrefix,
            timeLabel,
            rowIndex: nextRowIndex,
            initialRow,
            allowRemove: rowControllers.length > 0,
         });

         nextRowIndex += 1;

         rowController.removeButtonEl?.addEventListener('click', () => {
            removeRow(rowController);
         });

         rowControllers.push(rowController);
         render();
         return rowController;
      }

      function getRows() {
         return rowControllers.map(readRowValues);
      }

      function validate() {
         return RecurringScheduleBuilder.validateRecurringScheduleRows(getRows());
      }

      function setRows(rows = []) {
         rowControllers.length = 0;
         nextRowIndex = 0;

         if (rows.length > 0) {
            rows.forEach((row) => {
               addRow(row);
            });
            return;
         }

         addRow();
      }

      function reset() {
         setRows();
      }

      addRowButtonEl?.addEventListener('click', () => {
         addRow();
      });

      reset();

      return {
         addRow,
         getRows,
         setRows,
         validate,
         reset,
      };
   }
}
