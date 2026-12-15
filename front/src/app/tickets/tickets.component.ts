import { Component, DestroyRef, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { EMPTY, catchError, switchMap, timer } from 'rxjs';
import { Ticket, TicketState } from './ticket.interface';

const REFRESH_MS = 10_000;

@Component({
  selector: 'app-tickets',
  templateUrl: './tickets.component.html',
  standalone: true,
  styleUrls: ['./tickets.component.css'],
})
export class TicketsComponent implements OnInit {
  tickets: Ticket[] = [];
  refreshFailed = false;
  labels = { available: 'Libre', reserved: 'Reservada', paid: 'Pagada' };
  summaryLabels = {
    available: 'Libres',
    reserved: 'Reservadas',
    paid: 'Pagadas',
  };
  states: TicketState[] = ['available', 'reserved', 'paid'];
  counts: Record<TicketState, number> = {
    available: 0,
    reserved: 0,
    paid: 0,
  };

  constructor(private http: HttpClient, private destroyRef: DestroyRef) {}

  ngOnInit(): void {
    timer(0, REFRESH_MS)
      .pipe(
        switchMap(() =>
          this.http.get<Ticket[]>('/api/tickets').pipe(
            catchError(() => {
              this.refreshFailed = true;
              return EMPTY;
            })
          )
        ),
        takeUntilDestroyed(this.destroyRef)
      )
      .subscribe((tickets) => {
        this.tickets = tickets;
        this.counts = this.countByState(tickets);
        this.refreshFailed = false;
      });
  }

  private countByState(tickets: Ticket[]): Record<TicketState, number> {
    const counts = { available: 0, reserved: 0, paid: 0 };
    for (const ticket of tickets) {
      counts[ticket.state]++;
    }
    return counts;
  }
}
