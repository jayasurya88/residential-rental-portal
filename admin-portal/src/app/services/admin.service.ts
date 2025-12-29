import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface DashboardResponse {
  dashboard: {
    total_users: number;
    total_units: number;
    available_units: number;
    occupied_units: number;
    pending_bookings: number;
    active_leases: number;
    occupancy_rate: number;
    monthly_revenue: number;
    recent_bookings: any[];
  };
}

export interface Booking {
  id: number;
  user_id: number;
  user_name: string;
  user_email: string;
  unit_id: number;
  unit_number: string;
  tower_name: string;
  requested_date: string;
  start_date?: string;
  end_date?: string;
  status: string;
  admin_notes?: string;
  created_at: string;
  updated_at: string;
}

export interface BookingsResponse {
  bookings: Booking[];
}

@Injectable({
  providedIn: 'root'
})
export class AdminService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getDashboard(): Observable<DashboardResponse> {
    return this.http.get<DashboardResponse>(`${this.apiUrl}/admin/dashboard`);
  }

  getBookings(): Observable<BookingsResponse> {
    return this.http.get<BookingsResponse>(`${this.apiUrl}/bookings`);
  }

  updateBookingStatus(bookingId: number, status: string, adminNotes?: string): Observable<{ booking: Booking; message: string }> {
    return this.http.put<{ booking: Booking; message: string }>(`${this.apiUrl}/bookings/${bookingId}`, {
      status: status,
      admin_notes: adminNotes
    });
  }

  getOccupancyReport(): Observable<{ occupancy_report: any[] }> {
    return this.http.get<{ occupancy_report: any[] }>(`${this.apiUrl}/admin/reports/occupancy`);
  }

  getPaymentReport(): Observable<{ payment_summary: any; recent_payments: any[] }> {
    return this.http.get<{ payment_summary: any; recent_payments: any[] }>(`${this.apiUrl}/admin/reports/payments`);
  }
}
