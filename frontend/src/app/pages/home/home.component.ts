import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { UnitsService } from '../../services/units.service';

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.scss']
})
export class HomeComponent implements OnInit {
  featuredUnits: any[] = [];
  loading = false;

  constructor(
    private unitsService: UnitsService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadFeaturedUnits();
  }

  loadFeaturedUnits(): void {
    this.loading = true;
    this.unitsService.getUnits({ limit: 6 }).subscribe({
      next: (response) => {
        this.featuredUnits = response.units;
        this.loading = false;
      },
      error: (error) => {
        console.error('Error loading featured units:', error);
        this.loading = false;
      }
    });
  }

  viewUnitDetails(unitId: number): void {
    this.router.navigate(['/units', unitId]);
  }
}
