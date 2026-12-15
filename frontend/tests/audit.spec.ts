import {test,expect} from '@playwright/test';
const design={project:'Reproduction',title:'Cross-device',methodology:'Test replay',engine:'photons',
 base:{experiment:'hom'},axes:{transmission:[0.25,0.5]},seeds:[10,100],repeats:1};

test('study JSON imports without executing and partial history can resume',async({page})=>{
 await page.goto('/');
 await page.getByRole('button',{name:'Research Center',exact:true}).click();
 await page.getByText('Import a study or design').click();
 await page.getByLabel('Study JSON').setInputFiles({name:'study.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(design))});
 await expect(page.getByLabel('Study title')).toHaveValue(design.title);
 const saved={id:'partial',kind:'study',status:'cancelled',config:design,created_at:new Date().toISOString(),summary:{runtime_s:null}};
 await page.route('**/api/history',r=>r.fulfill({json:[saved]}));
 await page.route('**/api/history/partial',r=>r.fulfill({json:{...saved,result:{kind:'study',rows:[]}}}));
 await page.reload();
 await page.getByRole('button',{name:'History',exact:true}).click();
 await page.getByRole('row').filter({hasText:design.title}).getByRole('button').click();
 await expect(page.getByRole('button',{name:'Resume saved trials'})).toBeVisible();
});

test('advanced editors, numeric CSV and keyboard focus',async({page})=>{
 await page.goto('/');
 await page.getByRole('button',{name:'Advanced Labs',exact:true}).click();
 await page.getByRole('button',{name:'Programmable photonics',exact:true}).click();
 await page.getByRole('combobox',{name:'Component',exact:true}).selectOption('P');
 await page.getByRole('button',{name:'Append component'}).click();
 await expect(page.getByRole('textbox',{name:'program',exact:true})).toHaveValue(/P 0 0.5/);
 await page.getByRole('button',{name:'Quantum networks',exact:true}).click();
 await page.getByText('Edit links individually').click();
 await page.getByRole('button',{name:'Add link'}).click();
 await expect(page.getByRole('button',{name:'Remove link 3'})).toBeVisible();
 await page.getByRole('button',{name:'Quantum machine learning',exact:true}).click();
 await page.getByText('Import inputs or exported run').click();
 const csv=Array.from({length:20},(_,i)=>[i,i%2].join(',')).join('\n');
 await page.getByLabel('Import lab JSON').setInputFiles({name:'demo.csv',mimeType:'text/csv',buffer:Buffer.from(csv)});
 await expect(page.locator('.wb textarea').first()).toHaveValue(/^\[\[0,0\],\[1,1\]/);
 await page.getByRole('button',{name:'Run model'}).focus();
 await page.keyboard.press('Enter');
 await expect(page.getByRole('heading',{name:'Computed results'})).toBeVisible({timeout:30000});
 await expect(page.getByRole('region',{name:'Held-out test'})).toHaveAttribute('tabindex','0');
});
