import {test, expect} from '@playwright/test';

test('photon counts, CSV, stale controls and saved scans', async ({page}) => {
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', {name, exact:true});
  await button('Quantum Optics').click();
  await button('Run photon scan').click();
  await expect(page.getByText('Hong–Ou–Mandel dip')).toBeVisible({timeout:30000});
  await expect(page.getByRole('row').filter({hasText:'(1, 1)'})).toContainText('0.00000');
  const download = page.waitForEvent('download');
  await page.getByRole('link', {name:'CSV'}).click();
  expect(await (await download).failure()).toBeNull();
  await button('Single-photon MZI').click();
  await expect(page.getByText(/Controls changed/)).toBeVisible();
  await button('Run photon scan').click();
  await expect(page.getByText('Single-photon fringe')).toBeVisible({timeout:30000});
  await expect(page.getByRole('row').filter({hasText:'(1, 0)'})).toContainText('1.00000');
  await page.getByLabel('Inspect scan point').press('Home');
  await expect(page.getByRole('row').filter({hasText:'(1, 0)'})).toContainText('0.00000');
  await button('History').click();
  await page.getByRole('row').filter({hasText:'Hong–Ou–Mandel'}).first().getByRole('button').click();
  await expect(page.getByText('Hong–Ou–Mandel dip')).toBeVisible();
  await page.setViewportSize({width:390,height:844});
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});
