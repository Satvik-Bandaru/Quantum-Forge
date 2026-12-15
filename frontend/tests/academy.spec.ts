import {test,expect} from '@playwright/test';
test('Academy stores the grade across reload',async({page})=>{
 await page.goto('/');
 const open=async()=>{
  await page.getByRole('button',{name:'Advanced Labs'}).click();
  await page.getByLabel('Laboratory',{exact:true}).selectOption('academy');
 };
 await open();
 await page.getByLabel('prediction',{exact:true}).fill('0.25');
 await page.getByRole('button',{name:'Run model'}).click();
 await expect(page.locator('.wb-metrics')).toContainText('Passed',{timeout:20000});
 await page.reload();
 await open();
 await expect(page.locator('option:checked').filter({hasText:'Born rule'})).toContainText('✓');
});
