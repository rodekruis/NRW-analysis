import { Page } from '@playwright/test';

import { expect, test, useScenario } from '@nrw-e2e/nrw/fixtures';
import { drillDown } from '@nrw-e2e/nrw/scenarios';

const { countryCodes } = drillDown;
const { eventName, initialLevel, drilledInto, defaultLayerLabel } =
  drillDown.event;

function getHistoryLength(page: Page): Promise<number> {
  return page.evaluate(() => window.history.length);
}

useScenario(drillDown);

test('back steps through opening an event, drilling down and toggling a layer in reverse order, and forward redoes them', async ({
  nrwPage,
}) => {
  // Arrange
  const { page, eventsPanel, exposedAdminAreas, layerPanel } = nrwPage;
  await nrwPage.goto({ countryCodes });
  const historyLength = await getHistoryLength(page);
  await eventsPanel.openEvent(eventName);
  // The map fits to the event, and writes that map view to the URL.
  await expect(page).toHaveURL(/[?&]z=/);
  await exposedAdminAreas.drillDown(drilledInto.name);
  await expect(exposedAdminAreas.selectedAdminArea).toHaveText(
    drilledInto.selectedAreaLabel,
  );
  await layerPanel.open();
  const layerToggle = layerPanel.layerToggle(defaultLayerLabel);
  await layerToggle.click();
  await expect(layerToggle).not.toBeChecked();
  // Map moves replace the URL, so only the 3 steps add a history entry.
  expect(await getHistoryLength(page)).toBe(historyLength + 3);

  // Act
  await page.goBack();

  // Assert
  await expect(layerToggle).toBeChecked();
  await expect(exposedAdminAreas.selectedAdminArea).toHaveText(
    drilledInto.selectedAreaLabel,
  );

  // Act
  await page.goBack();

  // Assert
  await expect(exposedAdminAreas.selectedAdminArea).toHaveCount(0);
  await expect(
    exposedAdminAreas.totalAreasText(initialLevel.label),
  ).toBeVisible();
  await expect(exposedAdminAreas.firstRowCells).toHaveText([
    initialLevel.firstRow.name,
    initialLevel.firstRow.exposedPopulation,
  ]);
  await expect(page).not.toHaveURL(/[?&]placeCode=/);
  await expect(page).toHaveURL(/[?&]event=\d+/);

  // Act
  await page.goBack();

  // Assert
  await expect(eventsPanel.openButton(eventName)).toBeVisible();
  await expect(page).not.toHaveURL(/[?&]event=/);
  await expect(nrwPage.eventDetail.root).toHaveCount(0);

  // Act
  await page.goForward();

  // Assert
  await expect(eventsPanel.openButton(eventName)).toHaveCount(0);
  await expect(page).toHaveURL(/[?&]event=\d+/);
});
