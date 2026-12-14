import {test,expect} from '@playwright/test';
test('design, export, reload and compare factorial studies',async({page})=>{
 await page.goto('/');
 const click=(name:string)=>page.getByRole('button',{name,exact:true}).click();
 await click('Research Center');
 await click('Run study');
 await expect(page.getByRole('combobox',{name:'Measure',exact:true})).toBeVisible({timeout:30000});
 await expect(page.locator('.wb tbody tr')).toHaveCount(6);
 for(const name of ['CSV','MD','HTML','JSON']){
  const download=page.waitForEvent('download');
  await page.getByRole('link',{name,exact:true}).click();
  expect(await (await download).failure()).toBeNull();
 }
 await page.getByLabel('Study title').fill('Replicated');
 await click('Run study');
 await expect(page.getByRole('heading',{name:'Interference / Replicated'})).toBeVisible({timeout:30000});
 await page.getByLabel('Compare with saved study').selectOption({index:1});
 await expect(page.locator('.wb tbody tr:first-child td:last-child')).toHaveText('0');
 await click('History');
 await page.getByRole('row').filter({hasText:'Coupler scan'}).first().getByRole('button').click();
 await expect(page.getByLabel('Study title')).toHaveValue('Coupler scan');
 await page.setViewportSize({width:390,height:844});
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});
