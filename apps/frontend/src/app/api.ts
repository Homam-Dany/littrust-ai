import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { Account, AdminAccount, AdminAccountPage, AdminOverview, BookDetail, BookPage, EditableRole, ImportReport, Overview, Role, Suggestion } from './models';

const BASE = '/api/v1';

export function describeError(error: unknown): string {
  if (error instanceof HttpErrorResponse) {
    if (typeof error.error?.detail === 'string') return error.error.detail;
    if (error.status === 413) return 'Le fichier dépasse la taille autorisée.';
    if (error.status === 0 || error.status >= 500) return 'Service indisponible. Réessayez dans un instant.';
  }
  return 'La demande a échoué. Veuillez réessayer.';
}

@Injectable({ providedIn: 'root' })
export class Api {
  private readonly http = inject(HttpClient);
  readonly user = signal<Account | null>(null);
  readonly sessionLoading = signal(true);
  readonly overview = signal<Overview | null>(null);

  private sessionRequest?: Promise<void>;

  loadSession(): Promise<void> {
    return this.sessionRequest ??= this.restoreSession();
  }

  private async restoreSession(): Promise<void> {
    try {
      this.user.set(await firstValueFrom(this.http.get<Account>(BASE + '/auth/me')));
    } catch {
      this.user.set(null);
    } finally {
      this.sessionLoading.set(false);
    }
  }

  async authenticate(action: 'login' | 'register', email: string, password: string): Promise<Account> {
    const user = await firstValueFrom(this.http.post<Account>(BASE + '/auth/' + action, { email, password }));
    this.user.set(user);
    return user;
  }

  async logout(): Promise<void> {
    await firstValueFrom(this.http.post<void>(BASE + '/auth/logout', null));
    this.user.set(null);
  }

  adminOverview() {
    return this.http.get<AdminOverview>(BASE + '/admin/overview');
  }

  adminAccounts(q: string, role: Role | '', offset: number) {
    const params = new HttpParams({ fromObject: { q, offset } });
    return this.http.get<AdminAccountPage>(BASE + '/admin/accounts', {
      params: role ? params.set('role', role) : params,
    });
  }

  changeAccountRole(accountId: number, role: EditableRole) {
    return this.http.patch<AdminAccount>(BASE + '/admin/accounts/' + accountId + '/role', { role });
  }

  async loadOverview(): Promise<Overview> {
    const data = await firstValueFrom(this.http.get<Overview>(BASE + '/catalog/overview'));
    this.overview.set(data);
    return data;
  }

  books(q = '', genre = '', offset = 0, limit = 12) {
    return this.http.get<BookPage>(BASE + '/books', { params: { q, genre, offset, limit } });
  }

  book(id: string) {
    return this.http.get<BookDetail>(BASE + '/books/' + encodeURIComponent(id));
  }

  async savePreferences(genres: string[]): Promise<void> {
    this.user.set(await firstValueFrom(this.http.put<Account>(BASE + '/profile/preferences', { genres })));
  }

  suggestions() {
    return this.http.get<Suggestion[]>(BASE + '/recommendations/personalized');
  }

  imports() {
    return this.http.get<ImportReport[]>(BASE + '/datasets');
  }

  import(file: File, source: string, license: string) {
    const params = new HttpParams({ fromObject: { source, license, confirm_publication: 'true' } });
    return this.http.post<ImportReport>(BASE + '/datasets/import', file, {
      params,
      headers: { 'Content-Type': 'text/csv' },
    });
  }
}
