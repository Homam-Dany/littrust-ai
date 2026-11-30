import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { firstValueFrom } from 'rxjs';
import { Api, describeError } from './api';
import { Icon } from './icon';
import { AdminAccount, AdminAccountPage, AdminOverview, EditableRole, Role } from './models';

const ROLE_LABELS: Record<Role, string> = {
  reader: 'Lecteur',
  researcher: 'Chercheur',
  admin: 'Administrateur',
};

@Component({
  imports: [FormsModule, RouterLink, Icon],
  templateUrl: './admin.html',
})
export class AdminPage {
  readonly api = inject(Api);
  readonly stats = signal<AdminOverview | null>(null);
  readonly statsError = signal('');
  readonly page = signal<AdminAccountPage | null>(null);
  readonly accountsError = signal('');
  readonly changeError = signal('');
  readonly saved = signal('');
  readonly drafts = signal<Partial<Record<number, EditableRole>>>({});
  readonly savingId = signal<number | null>(null);
  readonly labels = ROLE_LABELS;
  query = '';
  roleFilter: Role | '' = '';
  private filters: { q: string; role: Role | '' } = { q: '', role: '' };
  private offset = 0;
  private listingRequest = 0;

  constructor() {
    void this.loadStats();
    void this.loadAccounts();
  }

  async loadStats() {
    this.statsError.set('');
    try {
      this.stats.set(await firstValueFrom(this.api.adminOverview()));
    } catch (error) {
      this.statsError.set(describeError(error));
    }
  }

  submitFilters() {
    this.filters = { q: this.query.trim(), role: this.roleFilter };
    void this.loadAccounts(0);
  }

  async loadAccounts(offset = this.offset) {
    const request = ++this.listingRequest;
    this.offset = offset;
    this.page.set(null);
    this.drafts.set({});
    this.accountsError.set('');
    try {
      const result = await firstValueFrom(this.api.adminAccounts(this.filters.q, this.filters.role, offset));
      if (request === this.listingRequest) this.page.set(result);
    } catch (error) {
      if (request === this.listingRequest) this.accountsError.set(describeError(error));
    }
  }

  setDraft(id: number, role: EditableRole) {
    this.drafts.update(drafts => ({ ...drafts, [id]: role }));
    this.changeError.set('');
    this.saved.set('');
  }

  async saveRole(account: AdminAccount) {
    const role = this.drafts()[account.id];
    if (!role || role === account.role || account.role === 'admin' || this.savingId() !== null) return;
    this.savingId.set(account.id);
    this.changeError.set('');
    this.saved.set('');
    try {
      await firstValueFrom(this.api.changeAccountRole(account.id, role));
      this.saved.set('Le rôle du compte a été mis à jour.');
      await Promise.all([this.loadStats(), this.loadAccounts()]);
    } catch (error) {
      this.changeError.set(describeError(error));
    } finally {
      this.savingId.set(null);
    }
  }
}
