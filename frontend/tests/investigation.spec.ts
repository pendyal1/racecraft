import {test,expect} from '@playwright/test';
const cases=[
 {id:'zandvoort',location:'Zandvoort',draft:'Pérez changed to intermediates earlier while Norris stayed on slicks longer in the wet. The tyre timing and grip warning support the gap reversal, although traffic and execution may also contribute.'},
 {id:'silverstone',location:'Silverstone',draft:'Hamilton pitted earlier for soft slicks while Norris stayed on intermediates during the drying crossover. The gap reversed after both stops. The timing cannot isolate every contribution.'},
 {id:'singapore',location:'Marina Bay',draft:'Russell stopped under the VSC for fresh medium tyres while Norris stayed on older hards. Russell then ran faster and closed the gap. A tyre-offset explanation is supported, but an overtake was not guaranteed.'},
];
for(const c of cases)test(`${c.location}: investigate, persist, coach, reconstruct`,async({page})=>{
 const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('/');if(c.id==='zandvoort'){await expect(page.getByRole('button',{name:/Investigate Zandvoort:/})).toBeVisible();await page.screenshot({path:`../docs/screenshots/${test.info().project.name}-case-files.png`,fullPage:true});}await page.getByRole('button',{name:new RegExp(`Investigate ${c.location}:`)}).click();
 await expect(page.getByRole('heading',{name:'Evidence desk'})).toBeVisible();
 await expect(page.getByRole('tab',{name:'Lap times'})).toBeEnabled();
 await expect(page.locator('#reconstruction')).toHaveCount(0);
 for(const type of ['Tyre stints','Pit stops','Crossing gaps','Weather','Race control']){
  const tab=page.getByRole('tab',{name:type,exact:true});await expect(tab).toBeEnabled();await tab.click();await expect(page.getByRole('tab',{name:'Lap times'})).toBeEnabled();
  await expect(page.getByRole('tabpanel')).toContainText('OpenF1');
 }
 await page.getByLabel('Your hypothesis',{exact:true}).fill(c.draft);
 await page.getByRole('checkbox',{name:'Tyre stints',exact:true}).check();await page.getByRole('checkbox',{name:'Crossing gaps',exact:true}).check();
 if(c.id==='zandvoort'){await page.getByRole('tab',{name:'Crossing gaps',exact:true}).click();await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:`../docs/screenshots/${test.info().project.name}-evidence-desk.png`,fullPage:true});}
 await page.reload();await expect(page.getByLabel('Your hypothesis',{exact:true})).toHaveValue(c.draft);await expect(page.getByRole('checkbox',{name:'Tyre stints',exact:true})).toBeChecked();
 await page.getByLabel('Question for the investigation coach').fill('What should I check to test my theory?');
 await page.getByRole('button',{name:'Request coach hint'}).click();await expect(page.locator('.coach-hint')).toBeVisible({timeout:65000});
 await expect(page.locator('#reconstruction')).toHaveCount(0);
 await expect(page.getByRole('button',{name:'Submit & reconstruct'})).toBeEnabled();
 await page.getByRole('button',{name:'Submit & reconstruct'}).click();await expect(page.locator('#reconstruction')).toBeVisible({timeout:65000});
 if(c.id==='silverstone'&&test.info().project.name==='desktop'){await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:'../docs/screenshots/reconstruction.png',fullPage:true});}
 await expect(page.getByRole('heading',{name:'Observed',exact:true})).toBeVisible();await expect(page.getByRole('heading',{name:'Still unresolved',exact:true})).toBeVisible();
 await page.reload();await expect(page.locator('#reconstruction')).toBeVisible();
 expect(errors).toEqual([]);
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1)).toBe(true);
});
test('unsupported mechanical explanation receives caution',async({page})=>{
 await page.goto('/#case=singapore');await expect(page.getByRole('tab',{name:'Tyre stints'})).toBeEnabled();await page.getByRole('tab',{name:'Tyre stints'}).click();await expect(page.getByRole('tab',{name:'Lap times'})).toBeEnabled();
 await page.getByLabel('Your hypothesis',{exact:true}).fill('Russell used fresh medium tyres after the VSC and closed the gap because a definite engine failure slowed Norris. This proves that a mechanical problem was the only cause.');
 await page.getByRole('checkbox',{name:'Lap times',exact:true}).check();await page.getByRole('checkbox',{name:'Tyre stints',exact:true}).check();
 await page.getByRole('button',{name:'Submit & reconstruct'}).click();await expect(page.locator('#reconstruction')).toBeVisible({timeout:65000});
 await expect(page.locator('.feedback-label')).toHaveText('ROOM TO REFINE');await expect(page.locator('.feedback')).toContainText('not established');
});
test('guide supports keyboard dismissal and focus containment',async({page})=>{
 await page.goto('/');await page.getByRole('button',{name:'How to investigate'}).click();await expect(page.getByRole('dialog')).toBeVisible();await page.getByRole('button',{name:'Close investigation guide'}).press('Shift+Tab');await expect(page.getByRole('button',{name:'Let’s investigate'})).toBeFocused();await page.keyboard.press('Escape');await expect(page.getByRole('dialog')).toHaveCount(0);
});
test('a delayed coach response cannot overwrite another case',async({page})=>{
 let release!:()=>void;const gate=new Promise<void>(r=>{release=r;});
 await page.route('**/api/cases/zandvoort/coach',async route=>{const response=await route.fetch();await gate;await route.fulfill({response});});
 await page.goto('/#case=zandvoort');await expect(page.getByRole('button',{name:'Request coach hint'})).toBeEnabled();
 await page.getByRole('button',{name:'Request coach hint'}).click();
 await page.locator('.site-header').getByRole('link',{name:'Case files 03'}).click();
 await page.getByRole('button',{name:/Investigate Silverstone:/}).click();await expect(page.getByRole('tab',{name:'Lap times'})).toBeEnabled();
 const draft='This Silverstone draft must stay attached to its own investigation.';
 await page.getByLabel('Your hypothesis',{exact:true}).fill(draft);
 const received=page.waitForResponse('**/api/cases/zandvoort/coach');release();await received;
 await page.getByRole('tab',{name:'Tyre stints'}).click();await expect(page.getByRole('tab',{name:'Lap times'})).toBeEnabled();
 await expect(page.locator('.coach-hint')).toHaveCount(0);await expect(page.getByLabel('Your hypothesis',{exact:true})).toHaveValue(draft);
 await expect(page.locator('.case-heading')).toContainText('Norris was ahead.');
});
