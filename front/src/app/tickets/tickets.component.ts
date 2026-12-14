import { Component, OnInit } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { Ticket } from './ticket.interface';
import { ModalComponent } from '../modal/modal.component';

@Component({
  selector: 'app-tickets',
  templateUrl: './tickets.component.html',
  standalone: true,
  imports: [MatDialogModule, MatSnackBarModule],
  styleUrls: ['./tickets.component.css'],
})
export class TicketsComponent implements OnInit {
  tickets: Ticket[] = [];
  labels = { available: 'Libre', reserved: 'Reservada', paid: 'Pagada' };

  constructor(
    private http: HttpClient,
    private dialog: MatDialog,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.getTickets();
  }

  openDialog(ticket: Ticket): void {
    this.dialog
      .open(ModalComponent, { data: ticket.id })
      .afterClosed()
      .subscribe((name?: string) => {
        if (name) {
          this.reserve(ticket.id, name);
        }
      });
  }

  getTickets(): void {
    this.http.get<Ticket[]>('/api/tickets').subscribe({
      next: (tickets) => (this.tickets = tickets),
      error: () => this.notify('No se pudieron cargar las boletas'),
    });
  }

  private reserve(id: string, name: string): void {
    this.http.post(`/api/tickets/${id}/reservation`, { name }).subscribe({
      next: () => {
        this.notify(`Reservaste la boleta ${id}`);
        this.getTickets();
      },
      error: (error: HttpErrorResponse) => {
        this.notify(error.error?.message ?? 'No se pudo reservar');
        this.getTickets();
      },
    });
  }

  private notify(message: string): void {
    this.snackBar.open(message, 'Cerrar', { duration: 5000 });
  }
}
