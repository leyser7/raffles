import { Component, OnInit } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatButtonToggleModule } from '@angular/material/button-toggle';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { Ticket, TicketState } from '../tickets/ticket.interface';
import { AuthService } from './auth.service';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [
    FormsModule,
    MatButtonModule,
    MatButtonToggleModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatSnackBarModule,
  ],
  templateUrl: './admin.component.html',
  styleUrl: './admin.component.css',
})
export class AdminComponent implements OnInit {
  email = '';
  password = '';
  filter: TicketState | 'all' = 'all';
  search = '';
  tickets: Ticket[] = [];
  labels = { available: 'Libre', reserved: 'Reservada', paid: 'Pagada' };
  private savedById = new Map<string, Ticket>();

  constructor(
    private http: HttpClient,
    private snackBar: MatSnackBar,
    public auth: AuthService
  ) {}

  ngOnInit(): void {
    if (this.auth.token) {
      this.load();
    }
  }

  login(): void {
    this.auth.login(this.email, this.password).subscribe({
      next: () => {
        this.password = '';
        this.load();
      },
      error: () => this.notify('Correo o contraseña incorrectos'),
    });
  }

  logout(): void {
    this.auth.logout();
    this.tickets = [];
    this.savedById.clear();
  }

  visibleTickets(): Ticket[] {
    const term = this.search.trim().toLowerCase();
    return this.tickets.filter((ticket) => {
      const stored = this.stored(ticket);
      const matchesState = this.filter === 'all' || stored.state === this.filter;
      const matchesTerm =
        !term ||
        ticket.id.includes(term) ||
        (stored.name ?? '').toLowerCase().includes(term);
      return matchesState && matchesTerm;
    });
  }

  count(state: TicketState): number {
    return this.tickets.filter((ticket) => this.stored(ticket).state === state)
      .length;
  }

  stored(ticket: Ticket): Ticket {
    return this.savedById.get(ticket.id) ?? ticket;
  }

  isDirty(ticket: Ticket): boolean {
    const stored = this.stored(ticket);
    return (
      ticket.state !== stored.state ||
      (ticket.name ?? '') !== (stored.name ?? '')
    );
  }

  load(): void {
    this.http
      .get<Ticket[]>('/api/admin/tickets', { headers: this.headers() })
      .subscribe({
        next: (tickets) => {
          this.tickets = tickets;
          this.savedById = new Map(tickets.map((t) => [t.id, { ...t }]));
        },
        error: (error) => this.fail(error),
      });
  }

  save(ticket: Ticket): void {
    const body = { state: ticket.state, name: ticket.name || null };
    this.http
      .put<Ticket>(`/api/admin/tickets/${ticket.id}`, body, {
        headers: this.headers(),
      })
      .subscribe({
        next: (saved) => {
          Object.assign(ticket, saved);
          this.savedById.set(ticket.id, { ...saved });
          this.notify(`Boleta ${ticket.id} guardada`);
        },
        error: (error) => this.fail(error),
      });
  }

  private headers(): Record<string, string> {
    return { Authorization: `Bearer ${this.auth.token}` };
  }

  private fail(error: HttpErrorResponse): void {
    if (error.status === 401) {
      this.logout();
      this.notify('La sesión venció, entra de nuevo');
      return;
    }
    this.notify(error.error?.message ?? 'Algo falló');
  }

  private notify(message: string): void {
    this.snackBar.open(message, 'Cerrar', { duration: 4000 });
  }
}
