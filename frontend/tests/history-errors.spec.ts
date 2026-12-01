import { expect, test, type Page } from '@playwright/test';
import { initialConnected } from '../src/connected/types';

const savedCircuit = {
  id: 'saved-circuit',
  kind: 'circuit',
  status: 'completed',
  config: { qubits: 2, gates: [], shots: 1024, seed: 42, gate_error: 0, readout_error: 0 },
  created_at: '2026-11-30T10:00:00Z',
  finished_at: '2026-11-30T10:00:01Z',
  progress: 'Completed',
  error: null,
  summary: { qubits: 2, runtime_s: 0.125 },
};

const corruptSummary = {
  detail: 'The saved experiment summary could not be read.',
  error_code: 'corrupt_record',
  record_id: savedCircuit.id,
  field: 'summary',
};

async function showHistory(page: Page) {
  await page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('button', { name: 'History', exact: true }).click();
}

test('an initial history error is visible and retry recovers while the service is ready', async ({ page }) => {
  let corrupt = true;
  await page.route('**/api/history', route => corrupt
    ? route.fulfill({ status: 500, json: corruptSummary })
    : route.fulfill({ json: [savedCircuit] }));

  await page.goto('/');
  await expect(page.getByRole('alert')).toContainText(corruptSummary.detail);
  await expect(page.getByText('Local simulator ready', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'retry connection', exact: true })).toBeHidden();

  await showHistory(page);
  await expect(page.getByRole('heading', { name: 'No experiments yet' })).toBeHidden();
  corrupt = false;
  await page.getByRole('button', { name: 'Refresh history' }).click();
  await expect(page.getByRole('row', { name: /Circuit simulation/ })).toBeVisible();
  await expect(page.getByRole('alert')).toBeHidden();
});

test('a failed refresh keeps the last saved history visible and marks it stale until it recovers', async ({ page }) => {
  let corrupt = false;
  await page.route('**/api/history', route => corrupt
    ? route.fulfill({ status: 500, json: corruptSummary })
    : route.fulfill({ json: [savedCircuit] }));

  await page.goto('/');
  await showHistory(page);
  const row = page.getByRole('row', { name: /Circuit simulation/ });
  await expect(row).toContainText('0.125 s');
  corrupt = true;
  const refresh = page.getByRole('button', { name: 'Refresh history' });
  await refresh.click();
  await expect(page.getByRole('alert')).toContainText(corruptSummary.detail);
  await expect(page.getByRole('alert')).toContainText(/showing previously loaded history/i);
  await expect(row).toContainText('0.125 s');
  await expect(page.getByText('Local simulator ready', { exact: true })).toBeVisible();

  corrupt = false;
  await refresh.click();
  await expect(page.getByRole('alert')).toBeHidden();
  await expect(row).toContainText('0.125 s');
});

test('opening a corrupt saved document shows the API error and leaves history available', async ({ page }) => {
  const corruptDocument = {
    ...corruptSummary,
    detail: 'The saved experiment document could not be read.',
    field: 'document',
  };
  await page.route('**/api/history', route => route.fulfill({ json: [savedCircuit] }));
  await page.route(`**/api/history/${savedCircuit.id}`, route =>
    route.fulfill({ status: 500, json: corruptDocument }));

  await page.goto('/');
  await showHistory(page);
  const row = page.getByRole('row', { name: /Circuit simulation/ });
  await row.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByRole('alert')).toContainText(corruptDocument.detail);
  await expect(page.getByRole('heading', { name: 'Experiment history' })).toBeVisible();
  await expect(row).toBeVisible();
});

test('an unsupported saved kind stays in history instead of opening another lab', async ({ page }) => {
  const legacy = { id: 'old-solver', kind: 'legacy_solver', status: 'completed', config: {} };
  await page.route('**/api/history', route => route.fulfill({ json: [legacy] }));
  await page.route(`**/api/history/${legacy.id}`, route =>
    route.fulfill({ json: { ...legacy, result: null } }));

  await page.goto('/');
  await showHistory(page);
  await page.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByRole('heading', { name: 'Experiment history' })).toBeVisible({ timeout: 2500 });
  await expect(page.getByRole('alert')).toContainText(/saved experiment configuration.*unsupported/i);
});

test('an incomplete saved circuit leaves the current editor controls intact', async ({ page }) => {
  const { summary, ...savedDocument } = savedCircuit;
  await page.route('**/api/history', route => route.fulfill({ json: [savedCircuit] }));
  await page.route(`**/api/history/${savedCircuit.id}`, route => route.fulfill({
    json: { ...savedDocument, config: { qubits: 2 }, result: null },
  }));

  await page.goto('/');
  const nav = page.getByRole('navigation', { name: 'Main navigation' });
  await nav.getByRole('button', { name: 'Circuit Builder', exact: true }).click();
  await page.getByLabel('Qubits', { exact: true }).selectOption('4');
  await showHistory(page);

  await page.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByRole('heading', { name: 'Experiment history' })).toBeVisible({ timeout: 2500 });
  await expect(page.getByRole('alert')).toContainText(/saved experiment configuration.*incomplete/i);
  await nav.getByRole('button', { name: 'Circuit Builder', exact: true }).click();
  await expect(page.getByLabel('Qubits', { exact: true })).toHaveValue('4');
});

test('a saved circuit still opens without optional gate metadata or a result', async ({ page }) => {
  const legacy = {
    id: 'old-circuit',
    kind: 'circuit',
    status: 'cancelled',
    config: { ...savedCircuit.config, qubits: 3, gates: [{ name: 'H', target: 2 }] },
  };
  await page.route('**/api/history', route => route.fulfill({ json: [legacy] }));
  await page.route(`**/api/history/${legacy.id}`, route =>
    route.fulfill({ json: { ...legacy, result: null } }));

  await page.goto('/');
  await showHistory(page);
  await page.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByLabel('Qubits', { exact: true })).toHaveValue('3');
  await expect(page.getByText('1 operations', { exact: true })).toBeVisible();
  await expect(page.locator('#circuit-diagram title')).toContainText('H on q2');
  await expect(page.getByRole('alert')).toBeHidden();
});

test('history displays unavailable legacy metadata without inventing inputs', async ({ page }) => {
  await page.route('**/api/history', route => route.fulfill({ json: [
    { id: 'legacy-circuit', kind: 'circuit', status: 'completed', config: null, summary: { runtime_s: null } },
    { id: 'old-run', status: 'cancelled' },
  ] }));

  await page.goto('/');
  await showHistory(page);
  const known = page.getByRole('row', { name: /Circuit simulation/ });
  await expect(known).toContainText(/qubits unknown.*seed unknown/i, { timeout: 2500 });
  await expect(known.getByRole('cell').nth(2)).toHaveText('—');
  await expect(known.getByRole('cell').nth(3)).toHaveText('—');
  await expect(page.getByRole('row', { name: /Unknown experiment type.*cancelled/i })).toBeVisible();
});

test('Overview displays complete totals only when every completed run has the metadata', async ({ page }) => {
  const legacy = { id: 'legacy-optimization', kind: 'optimization', status: 'completed', summary: null };
  const secondCircuit = {
    ...savedCircuit,
    id: 'second-circuit',
    config: { ...savedCircuit.config, qubits: 4 },
    summary: { runtime_s: 0.5, qubits: 4 },
  };
  let secondRun: typeof legacy | typeof secondCircuit = legacy;
  await page.route('**/api/history', route => route.fulfill({ json: [savedCircuit, secondRun] }));

  await page.goto('/');
  await showHistory(page);
  await expect(page.getByRole('row', { name: /Optimization comparison/ })).toBeVisible();
  const overview = page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('button', { name: 'Overview', exact: true });
  await overview.click();
  const completed = page.getByText('completed runs', { exact: true }).locator('..').locator('b');
  const largest = page.getByText('largest completed simulation', { exact: true }).locator('..').locator('b');
  const runtime = page.getByText('compute time in these records', { exact: true }).locator('..').locator('b');
  await expect(completed).toHaveText('2');
  await expect.soft(largest).toHaveText('—');
  await expect.soft(runtime).toHaveText('—');

  secondRun = secondCircuit;
  await showHistory(page);
  await page.getByRole('button', { name: 'Refresh history' }).click();
  await expect(page.getByRole('row', { name: /second-c/ })).toBeVisible();
  await overview.click();
  await expect(largest).toHaveText('4 qubits');
  await expect(runtime).toHaveText('0.63 s');
});

test('Challenges counts supported saved evidence when legacy optimization inputs are missing', async ({ page }) => {
  const legacy = { id: 'legacy-optimization', kind: 'optimization', status: 'completed', summary: null };
  const incomplete = {
    id: 'partial-triangle',
    kind: 'optimization',
    status: 'completed',
    summary: { best_quality: 1 },
    config: { problem: 'maxcut', nodes: 3 },
  };
  const triangle = {
    ...incomplete,
    id: 'verified-triangle',
    config: { ...incomplete.config, edges: [[0, 1, 1], [1, 2, 1], [0, 2, 1]] },
  };
  const knapsack = {
    ...incomplete,
    id: 'verified-knapsack',
    config: { problem: 'knapsack', weights: [2, 3], values: [3, 5], capacity: 3 },
  };
  let includeTriangle = false;
  await page.route('**/api/history', route => route.fulfill({
    json: [legacy, incomplete, knapsack, ...(includeTriangle ? [triangle] : [])],
  }));

  await page.goto('/');
  await showHistory(page);
  await expect(page.getByRole('row', { name: /Optimization comparison/ })).toBeVisible();
  const challenges = page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('button', { name: /^Challenges/ });
  await challenges.click();
  await expect(page.getByText('1 of 3 challenges verified from saved experiments', { exact: true })).toBeVisible();

  includeTriangle = true;
  await showHistory(page);
  await page.getByRole('button', { name: 'Refresh history' }).click();
  await expect(page.getByRole('row', { name: /Max-Cut comparison/ })).toHaveCount(2);
  await challenges.click();
  await expect(page.getByText('2 of 3 challenges verified from saved experiments', { exact: true })).toBeVisible();
});

test('a saved thermal network with missing stages leaves the connected editor draft intact', async ({ page }) => {
  const apparatus = {
    ...initialConnected.apparatus,
    cryostat: { ...initialConnected.apparatus.cryostat, elapsed_s: 1476 },
  };
  const legacy = {
    id: 'old-thermal-run',
    kind: 'connected',
    status: 'cancelled',
    config: { ...initialConnected, apparatus },
  };
  let missingStages = true;
  await page.route('**/api/history', route => route.fulfill({ json: [legacy] }));
  await page.route(`**/api/history/${legacy.id}`, route => route.fulfill({ json: {
    ...legacy,
    result: null,
    config: missingStages ? {
      ...legacy.config,
      apparatus: { ...apparatus, cryostat: { ...apparatus.cryostat, thermal_model: 'thermal_network', network: {} } },
    } : legacy.config,
  } }));

  await page.goto('/');
  const connectedLab = page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('button', { name: 'Connected Instruments', exact: true });
  await connectedLab.click();
  const elapsed = page.getByLabel('Elapsed simulated time (s)', { exact: true });
  await elapsed.fill('1980');
  await showHistory(page);
  await page.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByRole('alert')).toContainText(/saved experiment configuration.*incomplete/i, { timeout: 2500 });
  await expect(page.getByRole('heading', { name: 'Experiment history' })).toBeVisible();
  await connectedLab.click();
  await expect(elapsed).toHaveValue('1980');

  missingStages = false;
  await showHistory(page);
  await page.getByRole('button', { name: 'Open experiment' }).click();
  await expect(page.getByLabel('Thermal model', { exact: true })).toHaveValue('legacy_exponential');
  await expect(elapsed).toHaveValue('1476');
  await expect(page.getByRole('alert')).toBeHidden();
});

test('an unreadable active job releases the UI without implying the experiment completed', async ({ page }) => {
  const active = {
    ...savedCircuit,
    id: 'unreadable-circuit',
    status: 'running',
    finished_at: null,
    progress: 'Simulating the circuit',
    summary: null,
    result: null,
  };
  const next = { ...active, id: 'next-circuit' };
  const detail = 'The saved experiment document could not be read.';
  let failure: 'transient' | 'corrupt' = 'transient';
  let submitted = 0;
  let activeReads = 0;
  await page.route('**/api/jobs', route => route.fulfill({ status: 202, json: ++submitted === 1 ? active : next }));
  await page.route('**/api/history', route => route.fulfill({ json: submitted ? [active] : [] }));
  await page.route(`**/api/jobs/${active.id}`, route => {
    activeReads++;
    return route.fulfill({ status: 500, json: failure === 'transient'
      ? { detail: 'The status request could not be read. Try again.' }
      : { detail, error_code: 'corrupt_record', record_id: active.id, field: 'document' } });
  });
  await page.route(`**/api/jobs/${next.id}`, route => route.fulfill({
    json: { ...next, status: 'failed', error: 'The next experiment reported a failure.' },
  }));

  await page.goto('/');
  const circuitLab = page.getByRole('navigation', { name: 'Main navigation' })
    .getByRole('button', { name: 'Circuit Builder', exact: true });
  await circuitLab.click();
  const start = page.getByRole('button', { name: 'Run circuit', exact: true });
  await start.click();
  await expect(page.getByRole('alert')).toContainText('The status request could not be read.');
  const running = page.getByText('Experiment in progress', { exact: true });
  await expect(running).toBeVisible();
  await expect(page.getByRole('button', { name: 'Simulating…', exact: true })).toBeDisabled();

  failure = 'corrupt';
  await expect(page.getByRole('alert')).toContainText(detail);
  await expect(page.getByRole('alert')).toContainText(/experiment status.*unknown/i);
  await expect(running).toBeHidden();
  await expect(page.getByText('Simulation complete', { exact: true })).toBeHidden();
  const readsBeforeRefresh = activeReads;

  await showHistory(page);
  const refreshed = page.waitForResponse(response => response.url().endsWith('/api/history'));
  await page.getByRole('button', { name: 'Refresh history' }).click();
  await refreshed;
  await expect(page.getByRole('row', { name: /unreadab/ })).toBeVisible();
  await circuitLab.click();
  await expect(start).toBeEnabled();
  await start.click();
  await expect(page.getByRole('alert')).toContainText('The next experiment reported a failure.');
  expect(activeReads).toBe(readsBeforeRefresh);
});
