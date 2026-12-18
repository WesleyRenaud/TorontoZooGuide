import { ConsoleOperationsClient } from '../../../api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../apiErrorMessageResolver.js';
import { ControllerHelper } from '../../helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../options/consoleOptionsLoader.js';
import { TransportationRouteId } from '../../../shared/enums/transportationRouteId.js';
import { ConsoleStatusPresenter } from '../../shell/consoleStatusPresenter.js';
import { Strings } from '../../../strings.js';

export class TransportationRouteController {
   static createTransportationRouteController({
      showButtonEl,
      panelEl,
      submitButtonEl,
      statusEl,
      transportationEl,
      startDateEl,
      endDateEl,
      summerRouteEl,
      winterRouteEl,
      activatePanel,
   } = {}) {
      const formFieldEls = [
         transportationEl,
         startDateEl,
         endDateEl,
         summerRouteEl,
         winterRouteEl,
      ];

      function getSelectedRoute() {
         if (summerRouteEl && summerRouteEl.checked) {
            return TransportationRouteId.SUMMER;
         }

         if (winterRouteEl && winterRouteEl.checked) {
            return TransportationRouteId.WINTER;
         }

         return '';
      }

      function getFormValues() {
         return {
            transportation: ControllerHelper.getFieldValue(transportationEl),
            route: getSelectedRoute(),
            startDate: ControllerHelper.getFieldValue(startDateEl),
            endDate: ControllerHelper.getFieldValue(endDateEl),
         };
      }

      function validateForm({ transportation, route, startDate, endDate }) {
         if (!transportation) {
            return Strings.validation.entityRequired(Strings.entityLabels.transportation);
         }

         if (!route) {
            return Strings.validation.entityRequired(Strings.labels.route);
         }

         return ControllerHelper.validateOptionalDateRange(startDate, endDate);
      }

      function resetForm() {
         ControllerHelper.resetFormFields(formFieldEls);

         if (summerRouteEl) {
            summerRouteEl.checked = true;
         }
      }

      async function show() {
         await ControllerHelper.loadOptionsAndShowPanel({
            statusEl,
            setStatus: ConsoleStatusPresenter.setStatus,
            loadOptions: ConsoleOptionsLoader.loadTransportations,
            populateOptions: ConsoleDropdownPopulator.populateTransportationDropdown,
            targetEl: transportationEl,
            resetForm,
            activatePanel,
            panelEl,
            errorMessage: Strings.loadErrors.entityOptions(Strings.entityLabels.transportations),
         });
      }

      function hide() {
         ControllerHelper.hideConsolePanel({
            panelEl,
            statusEl,
            setStatus: ConsoleStatusPresenter.setStatus,
         });
      }

      async function submitRouteChange({ transportation, route, startDate, endDate }) {
         let normalizedStartDate = null;
         let normalizedEndDate = null;

         if (startDate) {
            normalizedStartDate = startDate;
         }

         if (endDate) {
            normalizedEndDate = endDate;
         }

         return ConsoleOperationsClient.setCurrentTransportationRoute({
            transportation,
            route,
            startDate: normalizedStartDate,
            endDate: normalizedEndDate,
         });
      }

      function handleSubmitSuccess(result) {
         ConsoleStatusPresenter.setStatus(
            statusEl,
            Strings.status.transportationRouteSet(result),
            'is-success'
         );

         resetForm();
      }

      async function onSubmitClick() {
         const formValues = getFormValues();

         ConsoleStatusPresenter.setStatus(statusEl, '');

         const validationError = validateForm(formValues);

         if (validationError) {
            ConsoleStatusPresenter.setStatus(statusEl, validationError, 'is-error');
            return;
         }

         try {
            const result = await submitRouteChange(formValues);

            if (result.success) {
               handleSubmitSuccess(result);
            }
            else {
               ConsoleStatusPresenter.setStatus(
                  statusEl,
                  ApiErrorMessageResolver.resolveConsoleMutationError(result),
                  'is-error'
               );
            }
         }
         catch (err) {
            ConsoleStatusPresenter.setStatus(statusEl, Strings.common.requestFailed, 'is-error');
         }
      }

      if (showButtonEl) {
         showButtonEl.addEventListener('click', show);
      }

      if (submitButtonEl) {
         submitButtonEl.addEventListener('click', onSubmitClick);
      }

      return {
         show,
         hide,
      };
   }
}
