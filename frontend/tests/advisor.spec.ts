import {test,expect} from '@playwright/test';
test('assistant composes a study without executing it',async({page})=>{
 await page.goto('/');
 await page.getByRole('button',{name:'Research Center'}).click();
 await page.getByText('Research assistant · inspect evidence and design a study').click();
 await page.getByRole('button',{name:'Analyze evidence'}).click();
 await page.getByRole('button',{name:'Load into designer'}).click();
 await expect(page.getByLabel('Research project')).toHaveValue('Replication');
 await expect(page.getByText('Experiment in progress')).toHaveCount(0);
});
