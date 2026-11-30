import { HttpErrorResponse, provideHttpClient, withInterceptors } from '@angular/common/http';
import { inject } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';
import { provideRouter, withInMemoryScrolling } from '@angular/router';
import { tap } from 'rxjs';
import { Api } from './app/api';
import { App } from './app/app';
import { routes } from './app/routes';

bootstrapApplication(App, {
  providers: [
    provideRouter(routes, withInMemoryScrolling({ scrollPositionRestoration: 'top', anchorScrolling: 'enabled' })),
    provideHttpClient(withInterceptors([(request, next) => {
      if (!request.url.startsWith('/api/v1/')) return next(request);
      const api = inject(Api);
      const account = api.user();
      const secured = ['GET', 'HEAD'].includes(request.method) ? request :
        request.clone({ setHeaders: { 'X-LitTrust-Request': '1' } });
      return next(secured).pipe(tap({
        error: (error: unknown) => {
          if (error instanceof HttpErrorResponse && error.status === 401 && account &&
              api.user() === account && !request.url.startsWith('/api/v1/auth/')) {
            api.user.set(null);
          }
        },
      }));
    }])),
  ],
}).catch((error: unknown) => console.error(error));
