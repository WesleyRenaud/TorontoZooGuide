import { AccessibilityConfig } from './accessibilityConfig.js';
import { AccessibilityExternalAssets } from './accessibilityExternalAssets.js';
import { spawn } from 'node:child_process';
import net from 'node:net';
import process from 'node:process';
import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class AccessibilityServer {
   static STARTUP_TIMEOUT_MS = 30000;

   static POLL_INTERVAL_MS = 150;

   static READ_ONLY_METHODS = new Set(['GET', 'HEAD', 'OPTIONS']);

   static TRANSIENT_FETCH_CODES = new Set([
      'UND_ERR_CONNECT_TIMEOUT',
      'ECONNREFUSED',
      'ECONNRESET',
   ]);

   constructor() {
      this.child = null;
      this.port = null;
      this.baseUrl = null;
      this.stderr = '';
   }

   static findFreePort() {
      return new Promise((resolve, reject) => {
         const server = net.createServer();

         server.unref();
         server.on('error', reject);
         server.listen(0, '127.0.0.1', () => {
            const address = server.address();

            if (!address || typeof address === 'string') {
               server.close(() => reject(new Error(FormatString.formatString(AccessibilityStrings.accessibility.messages.noEphemeralPort))));
               return;
            }

            const port = address.port;

            server.close(() => resolve(port));
         });
      });
   }

   static sleep(ms) {
      return new Promise(resolve => {
         setTimeout(resolve, ms);
      });
   }

   static isTransientFetchError(error) {
      const code = error?.cause?.code ?? error?.code;

      return AccessibilityServer.TRANSIENT_FETCH_CODES.has(code);
   }

   static async fetch(url, options = {}) {
      const deadline = Date.now() + AccessibilityConfig.PAGE_TIMEOUT_MS;
      let lastError = null;

      while (Date.now() < deadline) {
         try {
            return await fetch(url, options);
         }
         catch (error) {
            lastError = error;

            if (!AccessibilityServer.isTransientFetchError(error) || Date.now() >= deadline) {
               throw error;
            }

            await AccessibilityServer.sleep(AccessibilityServer.POLL_INTERVAL_MS);
         }
      }

      throw lastError;
   }

   static isMutatingRequest(method, pathname) {
      const upperMethod = String(method).toUpperCase();

      if (AccessibilityServer.READ_ONLY_METHODS.has(upperMethod)) {
         return false;
      }

      if (upperMethod === 'POST' && (pathname.startsWith('/get-') || pathname === '/search')) {
         return false;
      }

      return true;
   }

   static async installWriteGuard(page, customRoutes = null) {
      await page.route('**/*', async route => {
         const request = route.request();
         const url = new URL(request.url());

         if (await AccessibilityExternalAssets.fulfillFromLocalCopy(route, url)) {
            return;
         }

         if (customRoutes && Object.prototype.hasOwnProperty.call(customRoutes, url.pathname)) {
            const handler = customRoutes[url.pathname];
            const response = await handler(request);

            await route.fulfill({
               status: response.status,
               contentType: 'application/json',
               body: JSON.stringify(response.body),
            });
            return;
         }

         if (!AccessibilityServer.isMutatingRequest(request.method(), url.pathname)) {
            await route.continue();
            return;
         }

         await route.fulfill({
            status: 200,
            contentType: 'application/json',
            body: JSON.stringify({ success: true }),
         });
      });
   }

   async start() {
      this.port = await AccessibilityServer.findFreePort();
      this.baseUrl = `http://127.0.0.1:${this.port}`;
      this.stderr = '';

      this.child = spawn('python3', ['-m', 'api', String(this.port)], {
         cwd: process.cwd(),
         env: {
            ...process.env,
            TZG_QUIET_HTTP_LOG: '1',
         },
         stdio: ['ignore', 'pipe', 'pipe'],
      });

      this.child.stdout.on('data', () => {});
      this.child.stderr.on('data', chunk => {
         this.stderr += String(chunk);
      });

      const deadline = Date.now() + AccessibilityServer.STARTUP_TIMEOUT_MS;
      const healthUrl = `${this.baseUrl}/map.html`;

      while (Date.now() < deadline) {
         if (this.child.exitCode !== null) {
            throw new Error(FormatString.formatString(AccessibilityStrings.accessibility.messages.serverExitedEarly, {
               code: this.child.exitCode,
               stderr: this.stderr,
            }));
         }

         try {
            const response = await fetch(healthUrl);

            if (response.ok) {
               return this.baseUrl;
            }
         } catch {
            // Server is still starting up.
         }

         await AccessibilityServer.sleep(AccessibilityServer.POLL_INTERVAL_MS);
      }

      await this.stop();
      throw new Error(FormatString.formatString(AccessibilityStrings.accessibility.messages.serverNotReady, {
         url: healthUrl,
         timeout: AccessibilityServer.STARTUP_TIMEOUT_MS,
      }));
   }

   async stop() {
      if (!this.child) {
         return;
      }

      const child = this.child;

      this.child = null;

      if (child.exitCode !== null) {
         return;
      }

      await new Promise(resolve => {
         const timer = setTimeout(() => {
            child.kill('SIGKILL');
            resolve();
         }, 3000);

         child.once('close', () => {
            clearTimeout(timer);
            resolve();
         });
         child.kill('SIGTERM');
      });
   }
}
