import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { Api } from './api';
import { Role } from './models';

export function dashboardPath(role: Role, destination: string | null): string {
  if (destination === 'lecteur') return '/lecteur';
  return { reader: '/lecteur', researcher: '/laboratoire', admin: '/admin' }[role];
}

function accessTo(requiredRole?: Role): CanActivateFn {
  return async route => {
    const api = inject(Api);
    const router = inject(Router);
    await api.loadSession();
    const account = api.user();
    if (!account) {
      return router.createUrlTree(['/connexion'], {
        queryParams: { espace: route.routeConfig?.path === 'lecteur' ? 'lecteur' : null },
      });
    }
    return !requiredRole || account.role === requiredRole ? true : router.createUrlTree(['/lecteur']);
  };
}

export const requireSession = accessTo();
export const requireAdmin = accessTo('admin');
