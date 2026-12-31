export class OfflineRecovery {
   static pendingTasks = new Set();

   static async runWithRetry(task) {
      try {
         await task();
      }
      catch {
         OfflineRecovery.retryWhenOnline(task);
      }
   }

   static retryWhenOnline(task) {
      if (OfflineRecovery.pendingTasks.size === 0) {
         window.addEventListener('online', OfflineRecovery.retryPending);
      }

      OfflineRecovery.pendingTasks.add(task);
   }

   static retryPending() {
      if (OfflineRecovery.pendingTasks.size === 0) {
         return;
      }

      const tasks = [...OfflineRecovery.pendingTasks];
      OfflineRecovery.pendingTasks.clear();
      window.removeEventListener('online', OfflineRecovery.retryPending);

      for (const task of tasks) {
         void OfflineRecovery.runWithRetry(task);
      }
   }
}
