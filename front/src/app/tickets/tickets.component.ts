import { Component, DestroyRef, OnInit } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { EMPTY, catchError, switchMap, timer } from 'rxjs';
import { Ticket, TicketState } from './ticket.interface';

const REFRESH_MS = 10_000;
const SECONDS_PER_ITEM = 4;
const MIN_TICKER_SECONDS = 24;

interface TickerItem {
  id: string;
  name: string;
  state: TicketState;
}

@Component({
  selector: 'app-tickets',
  templateUrl: './tickets.component.html',
  standalone: true,
  styleUrls: ['./tickets.component.css'],
})
export class TicketsComponent implements OnInit {
  title = 'Rifa de Pesebre · Navidad · Alfonso López';
  tickets: Ticket[] = [];
  refreshFailed = false;
  tickerItems: TickerItem[] = [];
  freeIds = '';
  tickerCopies: number[] = [0];
  tickerSeconds = MIN_TICKER_SECONDS;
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
        this.updateTicker(tickets);
        this.refreshFailed = false;
      });
  }

  private updateTicker(tickets: Ticket[]): void {
    this.tickerItems = tickets
      .filter((ticket) => ticket.state !== 'available')
      .map((ticket) => ({
        id: ticket.id,
        name: ticket.name ?? '',
        state: ticket.state,
      }));
    this.freeIds = tickets
      .filter((ticket) => ticket.state === 'available')
      .map((ticket) => ticket.id)
      .join(', ');
    this.tickerCopies = this.counts.available > 0 ? [0, 1] : [0];
    this.tickerSeconds = Math.max(
      MIN_TICKER_SECONDS,
      (this.tickerItems.length + 1) * SECONDS_PER_ITEM
    );
  }

  private countByState(tickets: Ticket[]): Record<TicketState, number> {
    const counts = { available: 0, reserved: 0, paid: 0 };
    for (const ticket of tickets) {
      counts[ticket.state]++;
    }
    return counts;
  }
}
