import { expect, Locator, Page } from '@playwright/test';

export class EventDetail {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  /** Only shown while an event is open, inside its event card. */
  get root(): Locator {
    return this.page.getByRole('article').getByRole('group');
  }

  get riverDischargeToggle(): Locator {
    return this.root.getByRole('button', {
      name: /^River discharge forecast:/,
    });
  }

  get riverDischargeChart(): Locator {
    return this.root.getByRole('img', {
      name: /^River discharge forecast chart/,
    });
  }

  dataSourceToggle(title: string): Locator {
    return this.root.getByRole('button', { name: title, exact: true });
  }

  /** The toggle points to its details while the data source is expanded. */
  async dataSourceDetails(title: string): Promise<Locator> {
    const toggle = this.dataSourceToggle(title);
    await expect(toggle).toHaveAttribute('aria-controls', /.+/);
    const detailsId = await toggle.getAttribute('aria-controls');
    if (detailsId === null) {
      throw new Error(`Data source '${title}' has no details`);
    }
    return this.page.locator(`[id="${detailsId}"]`);
  }
}
