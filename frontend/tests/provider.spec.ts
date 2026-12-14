import {test,expect} from '@playwright/test';
test('optional provider stays offline and needs confirmation',async({page})=>{
 await page.route('**/api/provider',route=>route.fulfill({status:403,json:{detail:'Braket disabled'}}));
 await page.goto('/');
 await page.getByRole('button',{name:'Advanced Labs'}).click();
 await page.getByText('External hardware · Amazon Braket').click();
 await page.getByRole('button',{name:'Discover devices'}).click();
 await expect(page.getByText('Braket disabled')).toBeVisible();
 await page.getByLabel('Device ARN').fill('test');
 let confirmed=false;
 page.once('dialog',async dialog=>{confirmed=true;await dialog.dismiss()});
 await page.getByRole('button',{name:'Review paid submission'}).click();
 expect(confirmed).toBe(true);
});
