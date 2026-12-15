import {test,expect} from '@playwright/test';
const ids=['symbolic','space','academy','molecules','network','business','hardware','fock','dynamic','correction','learning'];
for(const id of ids)test('execute '+id,async({page})=>{
 const errors:string[]=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');
 await page.getByRole('button',{name:'Advanced Labs',exact:true}).click();
 await page.getByLabel('Laboratory',{exact:true}).selectOption(id);
 await page.getByRole('button',{name:'Run model'}).click();
 await expect(page.getByRole('heading',{name:'Computed results'})).toBeVisible({timeout:35000});
 await expect(page.locator('.wb tbody tr').first()).toBeVisible();
 await page.getByRole('button',{name:'History',exact:true}).click();
 await page.getByRole('row').filter({hasText:'Advanced · '+id}).first().getByRole('button').click();
 await expect(page.getByRole('heading',{name:'Computed results'})).toBeVisible();
 await page.setViewportSize({width:390,height:844});
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
 expect(errors).toEqual([]);
});
