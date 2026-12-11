import { Locator, Page } from '@playwright/test';

export class NrwMap {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  // Mapbox's own class names are a stable third-party API, unlike our
  // generated CSS-module class names.
  get canvas(): Locator {
    return this.page.locator('.mapboxgl-canvas');
  }

  get eventMarkers(): Locator {
    return this.page.locator('.mapboxgl-marker').getByRole('button');
  }

  get hoveredEventMarkers(): Locator {
    return this.page.locator('.mapboxgl-marker [data-hovered]');
  }

  /** A marker button is named by its popup: hazard, event name and date. */
  eventMarkerButton(eventName: string): Locator {
    return this.page
      .locator('.mapboxgl-marker')
      .getByRole('button', { name: eventName });
  }
}
