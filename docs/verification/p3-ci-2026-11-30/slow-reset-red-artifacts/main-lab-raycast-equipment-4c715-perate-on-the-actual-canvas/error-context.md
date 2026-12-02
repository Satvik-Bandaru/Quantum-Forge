# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: main-lab.spec.ts >> raycast equipment clicks and camera navigation operate on the actual canvas
- Location: tests/main-lab.spec.ts:19:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: "3.500,3.150,8.350"
Received: "2.571,2.994,7.363"

Call Log:
- Timeout 5000ms exceeded while waiting on the predicate
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - complementary [ref=e4]:
    - link "Quantum Forge RESEARCH PLATFORM" [ref=e5] [cursor=pointer]:
      - /url: "#"
      - generic [ref=e10]:
        - text: Quantum Forge
        - generic [ref=e11]: RESEARCH PLATFORM
    - generic [ref=e12]: QUANTUM COMPUTING + SCIENCE
    - generic [ref=e14]: WORKSPACE
    - navigation "Main navigation" [ref=e15]:
      - button "Main Quantum Lab" [ref=e16] [cursor=pointer]
      - button "Connected Instruments" [ref=e23] [cursor=pointer]
      - button "Overview" [ref=e29] [cursor=pointer]
      - button "Physical Quantum Lab" [ref=e36] [cursor=pointer]
      - button "Photonics Lab" [ref=e40] [cursor=pointer]
      - button "Quantum Optics" [ref=e44] [cursor=pointer]
      - button "Error Correction" [ref=e48] [cursor=pointer]
      - button "Experiments" [ref=e54] [cursor=pointer]
      - button "Virtual Computer" [ref=e60] [cursor=pointer]
      - button "QUBO Lab" [ref=e65] [cursor=pointer]
      - button "Optimization Lab" [ref=e77] [cursor=pointer]
      - button "Circuit Builder" [ref=e81] [cursor=pointer]
      - button "Algorithm Studio" [ref=e87] [cursor=pointer]
      - button "Challenges 3" [ref=e91] [cursor=pointer]:
        - generic [ref=e98]: Challenges
        - generic [ref=e99]: "3"
      - button "History" [ref=e100] [cursor=pointer]
      - button "Roadmap" [ref=e106] [cursor=pointer]
    - generic [ref=e110]:
      - generic [ref=e111]:
        - generic [ref=e112]: Local simulator ready
        - paragraph [ref=e115]: CPU powered. Curiosity driven.No quantum hardware required.
        - generic [ref=e116]:
          - text: 12 qubits max
          - generic [ref=e120]: 1 job at a time
      - button "Open learning guide" [ref=e121] [cursor=pointer]
      - generic [ref=e127]:
        - text: Quantum Forge
        - generic [ref=e128]: v0.6 · Connected physical lab
  - main [ref=e129]:
    - generic [ref=e130]:
      - generic [ref=e131]:
        - generic [ref=e132]: Workspace
        - generic [ref=e135]: Main Quantum Lab
      - generic [ref=e136]:
        - generic "Experience mode" [ref=e137]:
          - button "Beginner" [ref=e138] [cursor=pointer]
          - button "Experiment" [ref=e139] [cursor=pointer]
          - button "Research" [ref=e140] [cursor=pointer]
        - generic [ref=e141]: QF
    - generic [ref=e142]:
      - generic [ref=e143]:
        - generic [ref=e144]:
          - generic [ref=e145]:
            - generic [ref=e146]: QUANTUM FORGE / THE RESEARCH FACILITY
            - heading "Main Quantum Laboratory" [level=1] [ref=e147]
            - paragraph [ref=e148]: Explore the equipment. Follow your curiosity into a working experiment.
          - button "Photo Gallery" [ref=e149] [cursor=pointer]
        - generic [ref=e154]:
          - generic [ref=e155]: Python simulator connectedEducational 3D facility
          - generic [ref=e158] [cursor=pointer]:
            - checkbox "Low graphics mode" [checked] [ref=e160]
            - text: Low graphics
        - generic [ref=e161]:
          - generic [ref=e162]:
            - generic [ref=e163]:
              - generic "Interactive 3D laboratory. Use arrow keys or W A S D to move, and Escape to release focus." [ref=e166]
              - generic: 3D environment ready
              - generic:
                - generic: 01 / MAIN FACILITY
                - text: A place for discovery.
            - generic [ref=e167]:
              - generic [ref=e168]: Drag to orbit · scroll to zoom · WASD to move
              - generic [ref=e172]:
                - button "Reset laboratory view" [active] [ref=e173] [cursor=pointer]: Reset view
                - button "Pause 3D" [ref=e177] [cursor=pointer]
            - generic "Equipment directory" [ref=e178]:
              - button "Select Quantum computer" [pressed] [ref=e179] [cursor=pointer]:
                - generic [ref=e180]: "01"
                - generic [ref=e181]: Quantum computing
              - button "Select Optical bench" [ref=e184] [cursor=pointer]:
                - generic [ref=e185]: "02"
                - generic [ref=e186]: Photonics
              - button "Select Qubit control workstation" [ref=e189] [cursor=pointer]:
                - generic [ref=e190]: "03"
                - generic [ref=e191]: Qubit control
              - button "Select Optimization workstation" [ref=e194] [cursor=pointer]:
                - generic [ref=e195]: "04"
                - generic [ref=e196]: Optimization
              - button "Select Research console" [ref=e199] [cursor=pointer]:
                - generic [ref=e200]: "05"
                - generic [ref=e201]: Research
            - paragraph [ref=e207]: "Low graphics: demand rendering, pixel ratio 1, no real-time shadows. Equipment models explain hardware; numerical results appear only after an experiment runs."
          - complementary "Equipment information" [ref=e208]:
            - generic [ref=e209]:
              - generic [ref=e210]: "01"
              - generic [ref=e211]: EQUIPMENT EXPLORER
            - heading "Quantum computer" [level=2] [ref=e212]
            - generic [ref=e213]: Dilution refrigerator
            - paragraph [ref=e214]: Explore the thermal stages, coaxial wiring and sample chamber of a superconducting-qubit system.
            - button "Move closer" [ref=e215] [cursor=pointer]
            - button [ref=e221] [cursor=pointer]:
              - img "Inside a dilution refrigerator" [ref=e222]
              - generic [ref=e223]: Real hardware photograph
            - generic [ref=e229]:
              - generic [ref=e230]: CONFIGURE CONNECTED EQUIPMENT
              - button "Configure refrigerator" [ref=e231] [cursor=pointer]
              - button "Configure quantum device" [ref=e234] [cursor=pointer]
            - generic [ref=e237]:
              - generic [ref=e238]: OPEN A WORKING MODULE
              - button "Connected Instruments" [ref=e239] [cursor=pointer]
              - button "Virtual Computer" [ref=e242] [cursor=pointer]
              - button "Circuit Builder" [ref=e245] [cursor=pointer]
              - button "Error Correction" [ref=e248] [cursor=pointer]
            - generic [ref=e251]:
              - heading "Your first experiment" [level=3] [ref=e257]
              - paragraph [ref=e258]: Prepare a Bell pair with H → CX and measure 1,024 shots.
              - code [ref=e259]: "|Φ⁺⟩ = (|00⟩ + |11⟩) / √2"
              - button "Run Bell experiment" [ref=e260] [cursor=pointer]
              - generic [ref=e263]: Local Qiskit Aer · seed 42 · zero configured noise
            - group [ref=e264]:
              - generic "About this educational model" [ref=e265] [cursor=pointer]
        - generic [ref=e266]:
          - generic [ref=e267]: Five connected research stations
          - button "Explore laboratory photographs" [ref=e271] [cursor=pointer]
      - generic [ref=e277]:
        - generic [ref=e278]: Quantum Forge Lab
        - generic [ref=e283]: Personal research playground · All execution is local CPU simulation
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test';
  2  | 
  3  | test('main laboratory is the landing page and loads actual 3D assets',async({page})=>{
  4  |  await page.setViewportSize({width:1512,height:1050});
  5  |  const failures:string[]=[];
  6  |  page.on('pageerror',error=>console.log('PAGE ERROR',error.message));
  7  |  page.on('console',message=>{if(message.type()==='error'||message.type()==='warning')console.log('BROWSER',message.text())});
  8  |  page.on('response',r=>{if(r.url().includes('/lab/')&&r.status()>=400)failures.push(r.url())});
  9  |  await page.goto('/');
  10 |  await expect(page.getByRole('heading',{name:'Main Quantum Laboratory',exact:true})).toBeVisible();
  11 |  await expect(page.getByRole('button',{name:'Main Quantum Lab',exact:true})).toHaveClass(/active/);
  12 |  try{await expect(page.getByText('3D environment ready',{exact:true})).toBeVisible({timeout:60000})}catch(error){await page.screenshot({path:'../docs/screenshots/main-lab-load-diagnostic.png',fullPage:true});console.log('ASSET FAILURES',failures);throw error}
  13 |  await expect(page.locator('[data-testid="lab-canvas"] canvas')).toBeVisible();
  14 |  await expect(page.getByRole('checkbox',{name:'Low graphics mode'})).toBeChecked();
  15 |  expect(failures).toEqual([]);
  16 |  await page.screenshot({path:'../docs/screenshots/main-lab-overview.png',fullPage:true});
  17 | });
  18 | 
  19 | test('raycast equipment clicks and camera navigation operate on the actual canvas',async({page})=>{
  20 |  await page.setViewportSize({width:1512,height:1050});
  21 |  await page.goto('/');
  22 |  await expect(page.getByText('3D environment ready',{exact:true})).toBeVisible({timeout:60000});
  23 |  const canvas=page.locator('[data-testid="lab-canvas"] canvas');
  24 |  const bounds=await canvas.boundingBox();
  25 |  expect(bounds).not.toBeNull();
  26 |  // Hit visible equipment meshes in the verified overview, not DOM station buttons.
  27 |  const targets=[
  28 |   {name:'Quantum computer',x:.525,y:.47},
  29 |   {name:'Optical bench',x:.35,y:.53},
  30 |   {name:'Qubit control workstation',x:.80,y:.49},
  31 |   {name:'Optimization workstation',x:.88,y:.65},
  32 |   {name:'Research console',x:.87,y:.80},
  33 |  ];
  34 |  for(const target of targets){
  35 |   await page.mouse.click(bounds!.x+bounds!.width*target.x,bounds!.y+bounds!.height*target.y);
  36 |   await expect(page.getByTestId('equipment-inspector').getByRole('heading',{name:target.name,exact:true})).toBeVisible();
  37 |  }
  38 |  await page.mouse.click(bounds!.x+bounds!.width*.525,bounds!.y+bounds!.height*.47);
  39 |  const initial=await canvas.getAttribute('data-camera-position');
  40 |  await page.getByRole('button',{name:'Move closer',exact:true}).click();
  41 |  await expect.poll(()=>canvas.getAttribute('data-camera-position')).not.toBe(initial);
  42 |  await expect.poll(async()=>{const p=(await canvas.getAttribute('data-camera-position'))!.split(',').map(Number);return Math.abs(p[2]-3.34)}).toBeLessThan(.01);
  43 |  await page.screenshot({path:'../docs/screenshots/main-lab-quantum-computer.png',fullPage:true});
  44 |  const close=await canvas.getAttribute('data-camera-position');
  45 |  await canvas.focus();
  46 |  await canvas.press('w');
  47 |  await expect.poll(()=>canvas.getAttribute('data-camera-position')).not.toBe(close);
  48 |  const walked=await canvas.getAttribute('data-camera-position');
  49 |  await page.mouse.move(bounds!.x+bounds!.width*.5,bounds!.y+bounds!.height*.5);
  50 |  await page.mouse.down();
  51 |  await page.mouse.move(bounds!.x+bounds!.width*.6,bounds!.y+bounds!.height*.52,{steps:8});
  52 |  await page.mouse.up();
  53 |  await expect.poll(()=>canvas.getAttribute('data-camera-position')).not.toBe(walked);
  54 |  // Diagnostic only: constrain subsequent render callbacks to expose frame-bound reset timing.
  55 |  await page.evaluate(()=>{
  56 |   const request=window.requestAnimationFrame.bind(window);
  57 |   window.requestAnimationFrame=callback=>request(()=>{window.setTimeout(()=>callback(performance.now()),600)});
  58 |  });
  59 |  await page.getByRole('button',{name:'Reset laboratory view',exact:true}).click();
> 60 |  await expect.poll(()=>canvas.getAttribute('data-camera-position')).toBe(initial);
     |                                                                     ^ Error: expect(received).toBe(expected) // Object.is equality
  61 | });
  62 | 
  63 | test('missing model is reported and retry recovers after the asset is restored',async({page})=>{
  64 |  await page.route('**/lab/models/dilution-refrigerator.glb',route=>route.abort());
  65 |  await page.goto('/');
  66 |  await expect(page.getByText('3D load failed',{exact:true})).toBeVisible({timeout:60000});
  67 |  await expect(page.getByText(/3D view unavailable:/)).toBeVisible();
  68 |  await page.unroute('**/lab/models/dilution-refrigerator.glb');
  69 |  await page.getByRole('button',{name:'Retry 3D',exact:true}).click();
  70 |  await expect(page.getByText('3D environment ready',{exact:true})).toBeVisible({timeout:60000});
  71 |  await page.getByRole('button',{name:'Select Optical bench',exact:true}).click();
  72 |  await page.getByTestId('equipment-inspector').getByRole('button',{name:'Photonics Lab',exact:true}).click();
  73 |  await expect(page.getByRole('heading',{name:'Photonics Lab',exact:true})).toBeVisible();
  74 | });
  75 | 
```