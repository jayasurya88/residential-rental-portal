import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface Unit {
  id: number;
  tower_id: number;
  tower_name?: string;
  unit_number: string;
  floor_number: number;
  bedroom_count: number;
  bathroom_count: number;
  area_sqft: number;
  rent_amount: number;
  status: string;
  description?: string;
  created_at?: string;
  updated_at?: string;
  amenities?: Amenity[];
}

export interface Amenity {
  id: number;
  name: string;
  description?: string;
  type: string;
  available_hours?: string;
  created_at?: string;
}

export interface Tower {
  id: number;
  name: string;
  address: string;
  description?: string;
  total_floors?: number;
  year_built?: number;
  created_at?: string;
  updated_at?: string;
  units_count?: number;
}

export interface UnitsResponse {
  units: Unit[];
}

export interface TowersResponse {
  towers: Tower[];
}

export interface AmenitiesResponse {
  amenities: Amenity[];
}

@Injectable({
  providedIn: 'root'
})
export class UnitsService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getUnits(params?: any): Observable<UnitsResponse> {
    const queryParams = new URLSearchParams();
    
    if (params) {
      Object.keys(params).forEach(key => {
        if (params[key] !== undefined && params[key] !== null) {
          queryParams.append(key, params[key]);
        }
      });
    }

    const url = queryParams.toString() 
      ? `${this.apiUrl}/units?${queryParams.toString()}`
      : `${this.apiUrl}/units`;

    return this.http.get<UnitsResponse>(url);
  }

  getUnit(id: number, includeAmenities: boolean = true): Observable<{ unit: Unit }> {
    const params = includeAmenities ? '?include_amenities=true' : '';
    return this.http.get<{ unit: Unit }>(`${this.apiUrl}/units/${id}${params}`);
  }

  getTowers(): Observable<TowersResponse> {
    return this.http.get<TowersResponse>(`${this.apiUrl}/units/towers`);
  }

  getAmenities(): Observable<AmenitiesResponse> {
    return this.http.get<AmenitiesResponse>(`${this.apiUrl}/units/amenities`);
  }

  createUnit(unitData: any): Observable<{ unit: Unit; message: string }> {
    return this.http.post<{ unit: Unit; message: string }>(`${this.apiUrl}/units`, unitData);
  }

  updateUnit(id: number, unitData: any): Observable<{ unit: Unit; message: string }> {
    return this.http.put<{ unit: Unit; message: string }>(`${this.apiUrl}/units/${id}`, unitData);
  }

  deleteUnit(id: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.apiUrl}/units/${id}`);
  }
}
