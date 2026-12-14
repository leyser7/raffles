import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, map, switchMap, tap } from 'rxjs';

interface Config {
  region: string;
  clientId: string;
}

interface AuthResponse {
  AuthenticationResult?: { IdToken: string };
}

/** Inicio de sesión contra Cognito. El token vive solo en memoria. */
@Injectable({ providedIn: 'root' })
export class AuthService {
  token: string | null = null;

  constructor(private http: HttpClient) {}

  login(email: string, password: string): Observable<void> {
    return this.http.get<Config>('/config.json').pipe(
      switchMap(({ region, clientId }) =>
        this.http.post<AuthResponse>(
          `https://cognito-idp.${region}.amazonaws.com/`,
          JSON.stringify({
            AuthFlow: 'USER_PASSWORD_AUTH',
            ClientId: clientId,
            AuthParameters: { USERNAME: email, PASSWORD: password },
          }),
          {
            headers: new HttpHeaders({
              'Content-Type': 'application/x-amz-json-1.1',
              'X-Amz-Target':
                'AWSCognitoIdentityProviderService.InitiateAuth',
            }),
          }
        )
      ),
      tap((response) => {
        this.token = response.AuthenticationResult?.IdToken ?? null;
        if (!this.token) {
          throw new Error('Cognito no devolvió un token');
        }
      }),
      map(() => undefined)
    );
  }

  logout(): void {
    this.token = null;
  }
}
