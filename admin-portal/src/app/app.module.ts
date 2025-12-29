import { NgModule } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { HttpClientModule } from '@angular/common/http';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';

// Components
import { HeaderComponent } from './components/header/header.component';
import { SidebarComponent } from './components/sidebar/sidebar.component';
import { LoadingSpinnerComponent } from './components/loading-spinner/loading-spinner.component';

// Pages
import { DashboardComponent } from './pages/dashboard/dashboard.component';
import { LoginComponent } from './pages/login/login.component';
import { UnitsManagementComponent } from './pages/units-management/units-management.component';
import { BookingsManagementComponent } from './pages/bookings-management/bookings-management.component';
import { TenantsManagementComponent } from './pages/tenants-management/tenants-management.component';
import { ReportsComponent } from './pages/reports/reports.component';
import { PageNotFoundComponent } from './pages/page-not-found/page-not-found.component';

// Guards
import { AdminAuthGuard } from './guards/admin-auth.guard';

@NgModule({
  declarations: [
    AppComponent,
    HeaderComponent,
    SidebarComponent,
    LoadingSpinnerComponent,
    DashboardComponent,
    LoginComponent,
    UnitsManagementComponent,
    BookingsManagementComponent,
    TenantsManagementComponent,
    ReportsComponent,
    PageNotFoundComponent
  ],
  imports: [
    BrowserModule,
    HttpClientModule,
    FormsModule,
    ReactiveFormsModule,
    AppRoutingModule
  ],
  providers: [
    AdminAuthGuard
  ],
  bootstrap: [AppComponent]
})
export class AppModule { }
