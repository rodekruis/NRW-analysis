import { Locator, Page } from '@playwright/test';

export class Notices {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  /** Shown in the navbar; the supported countries still load. */
  get unsupportedCountriesNotice(): Locator {
    return this.page.getByRole('alert').filter({
      hasText: 'One or more countries are not supported by NRW',
    });
  }

  /** Replaces the map and the events panel. */
  get invalidCountryError(): Locator {
    return this.page.getByRole('alert').filter({
      hasText: 'This country is invalid',
    });
  }

  async dismissUnsupportedCountriesNotice(): Promise<void> {
    await this.unsupportedCountriesNotice
      .getByRole('button', { name: 'Dismiss' })
      .click();
  }
}
