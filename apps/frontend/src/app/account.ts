import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule, NgForm } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Api, describeError } from './api';
import { dashboardPath } from './auth-navigation';

@Component({
  imports: [FormsModule, RouterLink],
  template: `
    <div class="page-intro">
      <h1>{{ registering ? 'Créer un compte lecteur' : 'Se connecter' }}</h1>
      <p>{{ registering ? 'Enregistrez vos préférences et retrouvez vos suggestions de lecture.' :
        'Accédez à votre espace lecteur, chercheur ou administrateur.' }}</p>
    </div>
    @if (api.sessionLoading()) {
      <p role="status">Vérification de la session…</p>
    } @else if (dashboard(); as path) {
      <p class="notice">Vous êtes connecté.</p>
      <a class="button primary" [routerLink]="path">Accéder à mon espace</a>
    } @else {
      <div class="panel form-panel">
        <form class="form-stack" #form="ngForm" (ngSubmit)="submit(form)">
          <label>Adresse e-mail
            <input type="email" name="email" required email maxlength="254" autocomplete="email"
              [(ngModel)]="email" #emailInput="ngModel"
              [attr.aria-invalid]="(emailInput.invalid && emailInput.touched) || null"
              [attr.aria-describedby]="emailInput.invalid && emailInput.touched ? 'account-email-error' : null">
          </label>
          @if (emailInput.invalid && emailInput.touched) {
            <p class="field-error" id="account-email-error" role="alert">
              {{ emailInput.hasError('required') ? 'Saisissez votre adresse e-mail.' : 'Saisissez une adresse e-mail valide.' }}
            </p>
          }
          <label>Mot de passe
            <input type="password" name="password" required minlength="12" maxlength="128"
              [autocomplete]="registering ? 'new-password' : 'current-password'" [(ngModel)]="password"
              #passwordInput="ngModel"
              [attr.aria-invalid]="(passwordInput.invalid && passwordInput.touched) || null"
              [attr.aria-describedby]="registering || (passwordInput.invalid && passwordInput.touched) ? 'account-password-help' : null">
          </label>
          @if (passwordInput.invalid && passwordInput.touched) {
            <p class="field-error" id="account-password-help" role="alert">
              {{ passwordInput.hasError('required') ? 'Saisissez votre mot de passe.' : 'Utilisez entre 12 et 128 caractères.' }}
            </p>
          } @else if (registering) {
            <p class="field-help" id="account-password-help">Utilisez au moins 12 caractères.</p>
          }
          @if (error()) { <p class="notice error" role="alert">{{ error() }}</p> }
          <button class="button primary" type="submit" [disabled]="busy()">
            {{ busy() ? 'Veuillez patienter…' : registering ? 'Créer mon compte' : 'Se connecter' }}
          </button>
        </form>
        @if (registering) {
          <p class="auth-alternative">Vous avez déjà un compte ? <a routerLink="/connexion" [queryParams]="{espace: destination}">Se connecter</a></p>
        } @else {
          <p class="auth-alternative">Première visite ? <a routerLink="/inscription">Créer un compte lecteur</a></p>
        }
      </div>
    }
  `,
})
export class AccountPage {
  readonly api = inject(Api);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  readonly registering = this.route.snapshot.data['action'] === 'register';
  readonly destination = this.route.snapshot.queryParamMap.get('espace');
  readonly dashboard = computed(() => {
    const account = this.api.user();
    return account ? dashboardPath(account.role, this.destination) : null;
  });
  readonly error = signal('');
  readonly busy = signal(false);
  email = '';
  password = '';

  async submit(form: NgForm) {
    if (this.busy()) return;
    this.error.set('');
    if (form.invalid) {
      form.form.markAllAsTouched();
      return;
    }
    this.busy.set(true);
    try {
      const user = await this.api.authenticate(
        this.registering ? 'register' : 'login', this.email.trim(), this.password,
      );
      this.password = '';
      await this.router.navigateByUrl(dashboardPath(user.role, this.destination));
    } catch (error) {
      this.error.set(describeError(error));
    } finally {
      this.busy.set(false);
    }
  }
}
