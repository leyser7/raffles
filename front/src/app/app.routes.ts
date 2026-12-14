import { Route } from '@angular/router';
import { AdminComponent } from './admin/admin.component';
import { TicketsComponent } from './tickets/tickets.component';

export const routes: Route[] = [
  { path: 'tickets', component: TicketsComponent },
  { path: 'admin', component: AdminComponent },
  { path: '**', redirectTo: 'tickets', pathMatch: 'full' },
];
