import { Component, OnInit } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Ticket } from '../tickets/ticket.interface';
import { AuthService } from './auth.service';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [
    FormsModule,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
  ],
  templateUrl: './admin.component.html',
  styleUrl: './admin.component.css',
})
export class AdminComponent implements OnInit {
  email = '';
  password = '';
  message = '';
  tickets: Ticket[] = [];

  constructor(private http: HttpClient, public auth: AuthService) {}

  ngOnInit(): void {
    if (this.auth.token) {
      this.load();
    }
  }

  login(): void {
    this.auth.login(this.email, this.password).subscribe({
      next: () => {
        this.password = '';
        this.message = '';
        this.load();
      },
      error: () => (this.message = 'Correo o contraseña incorrectos'),
    });
  }

  load(): void {
    this.http
      .get<Ticket[]>('/api/admin/tickets', { headers: this.headers() })
      .subscribe({
        next: (tickets) => (this.tickets = tickets),
        error: (error) => this.fail(error),
      });
  }

  save(ticket: Ticket): void {
    const body = { state: ticket.state, name: ticket.name || null };
    this.http
      .put(`/api/admin/tickets/${ticket.id}`, body, {
        headers: this.headers(),
      })
      .subscribe({
        next: () => {
          this.message = `Boleta ${ticket.id} guardada`;
          this.load();
        },
        error: (error) => this.fail(error),
      });
  }

  private headers(): Record<string, string> {
    return { Authorization: `Bearer ${this.auth.token}` };
  }

  private fail(error: HttpErrorResponse): void {
    if (error.status === 401) {
      this.auth.logout();
      this.message = 'La sesión venció, entra de nuevo';
      return;
    }
    this.message = error.error?.message ?? 'Algo falló';
  }
}
