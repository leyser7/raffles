export type TicketState = 'available' | 'reserved' | 'paid';

export interface Ticket {
  id: string;
  state: TicketState;
  name?: string;
}
