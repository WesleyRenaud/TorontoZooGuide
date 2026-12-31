import { ApiClientHelper } from './apiClientHelper.js';
import { OfflineRecovery } from '../offline/offlineRecovery.js';
import { ConnectionStatus } from '../shared/connectionStatus.js';

export class ApiClient {
   static async postJson(url, data = {}) {
      let response;

      try {
         response = await fetch(url, ApiClientHelper.buildJsonRequestOptions(data));
      }
      catch (error) {
         ConnectionStatus.reportFailure();
         throw error;
      }

      const payload = await ApiClientHelper.readJsonResponse(response, url);

      if (!response.ok) {
         throw ApiClientHelper.buildHttpError(response, payload, url);
      }

      ConnectionStatus.hide();
      OfflineRecovery.retryPending();

      return payload;
   }
}
