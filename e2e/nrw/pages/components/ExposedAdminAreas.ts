import { Locator, Page } from '@playwright/test';

export class ExposedAdminAreas {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  get table(): Locator {
    return this.page.getByRole('table', { name: 'Exposed areas:' });
  }

  /** The header row has column headers, not cells. */
  get rows(): Locator {
    return this.table
      .getByRole('row')
      .filter({ has: this.page.getByRole('cell') });
  }

  get firstRowCells(): Locator {
    return this.rows.first().getByRole('cell');
  }

  /** At the deepest admin level, the selected area is a row instead of a level. */
  get selectedRow(): Locator {
    return this.rows.and(this.page.locator('[aria-current="location"]'));
  }

  /** The value after the "Selected area:" label. */
  get selectedAdminArea(): Locator {
    return this.page.getByText('Selected area:').locator('span');
  }

  /** Hidden from the accessibility tree while there is nothing to go back to. */
  get backButton(): Locator {
    return this.page.getByRole('button', { name: 'Back', exact: true });
  }

  totalAreasText(label: string): Locator {
    return this.page.getByText(`Total exposed ${label}:`);
  }

  async drillDown(adminAreaName: string): Promise<void> {
    await this.rows
      .getByRole('button', { name: adminAreaName, exact: true })
      .click();
  }

  async drillUp(): Promise<void> {
    await this.backButton.click();
  }
}
