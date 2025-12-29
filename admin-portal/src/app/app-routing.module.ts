import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { LoginComponent } from './pages/login/login.component';
import { DashboardComponent } from './pages/dashboard/dashboard.component';
import { UnitsManagementComponent } from './pages/units-management/units-management.component';
import { BookingsManagementComponent } from './pages/bookings-management/bookings-management.component';
import { TenantsManagementComponent } from './pages/tenants-management/tenants-management.component';
import { ReportsComponent } from './pages/reports/reports.component';
import { PageNotFoundComponent } from './pages/page-not-found/page-not-found.component';
import { AdminAuthGuard } from './guards/admin-auth.guard';

const routes: Routes = [
  { path: '', redirectTo: '/login', pathMatch: 'full' },
  { path: 'login', component: LoginComponent },
  { 
    path: 'dashboard', 
    component: DashboardComponent,
    canActivate: [AdminAuthGuard]
  },
  { 
    path: 'units', 
    component: UnitsManagementComponent,
    canActivate: [AdminAuthGuard]
  },
  { 
    path: 'bookings', 
    component: BookingsManagementComponent,
    canActivate: [AdminAuthGuard]
  },
  { 
    path: 'tenants', 
    component: TenantsManagementComponent,
    canActivate: [AdminAuthGuard]
  },
  { 
    path: 'reports', 
    component: ReportsComponent,
    canActivate: [AdminAuthGuard]
  },
  { path: '**', component: PageNotFoundComponent }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
