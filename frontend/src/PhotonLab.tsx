import {useState} from 'react';
import {Play, Waves} from 'lucide-react';
import {sameConfig} from './api';
import {Evidence, LabMetric, Scope} from './LabCommon';
import type {LabResult, PhotonConfig, Run} from './types';

export const initialPhotons: PhotonConfig = {
  experiment: 'hom', transmission: 0.5, contrast: 1, shots: 1024, seed: 42,
};

interface Props {
  config: PhotonConfig;
  setConfig: (config: PhotonConfig) => void;
  run: Run | null;
  start: () => void;
  busy: boolean;
}

function Scan({run, config}: Pick<Props, 'config'> & {run: Run}) {
  const result = run.result as unknown as LabResult;
  const single = (run.config as PhotonConfig).experiment === 'single';
  const axis = single ? 'phase_rad' : 'delay_sigma';
  const label = single ? 'Phase (rad)' : 'Delay (σ)';
  const outcomes = single ? ['10','01'] : ['11','20','02'];
  const [index, setIndex] = useState(Math.floor(result.series.length / 2));
  const row = result.series[index];

  return <section className="panel lab-output">
    <div className="panel-title"><h2>{single ? 'Single-photon fringe' : 'Hong–Ou–Mandel dip'}</h2></div>
    {!sameConfig(config,run.config) && <p className="notice">Controls changed. This scan shows the saved settings.</p>}
    <Scope data={result.series} x={axis} xLabel={label} yLabel={single ? 'D0 probability' : 'Coincidence probability'}
      reference={row[axis]} lines={[
        {key:'p_'+outcomes[0],name:'Exact probability',color:'#33dce5'},
        {key:'frequency',name:'Sampled fraction',color:'#bc98ff',dash:'4 3'},
      ]}/>
    <label className="field"><span>{label} · {row[axis].toFixed(3)}</span>
      <input type="range" aria-label="Inspect scan point" min={0} max={result.series.length-1}
        value={index} onChange={e=>setIndex(Number(e.target.value))}/>
    </label>
    <div className="lab-metrics">
      <LabMetric label="Scan visibility" value={result.metrics.visibility}/>
      <LabMetric label="Sampled fraction" value={row.frequency}/>
      <LabMetric label="Expected standard error" value={row.stderr}/>
    </div>
    <table><thead><tr><th>Photons (D0, D1)</th><th>Probability</th><th>Counts</th></tr></thead>
      <tbody>{outcomes.map(state=><tr key={state}>
        <td>({state[0]}, {state[1]})</td><td>{row['p_'+state].toFixed(5)}</td><td>{row['count_'+state]}</td>
      </tr>)}</tbody>
    </table>
    <Evidence run={run}/>
  </section>;
}

export default function PhotonLab({config,setConfig,run,start,busy}: Props) {
  const single = config.experiment === 'single';
  const controls = [
    ['transmission','Splitter transmission',0,1,0.01],
    ['contrast',single ? 'Path coherence' : 'Peak squared overlap',0,1,0.01],
    ['shots','Trials per point',1,65536,1],
    ['seed','Seed',0,2147483647,1],
  ] as const;

  return <>
    <div className="section-intro"><div>
      <span className="eyebrow">QUANTUM OPTICS · PHOTON COUNTING</span>
      <h1>Quantum Optics</h1>
      <p>Compare exact two-mode probabilities with photon counts from 81 independent settings.</p>
    </div></div>
    <div className="results-column">
      <form className="panel" onSubmit={event=>{event.preventDefault(); start()}}>
        <fieldset disabled={busy}>
          <div className="row lab-presets">
            {(['hom','single'] as const).map(experiment=>
              <button key={experiment} type="button" aria-pressed={config.experiment===experiment}
                className={config.experiment===experiment?'button primary':'button'}
                onClick={()=>setConfig({...config,experiment})}>
                {experiment==='single'?'Single-photon MZI':'Hong–Ou–Mandel'}
              </button>)}
          </div>
          <p>{single
            ? 'Send one photon through two identical splitters. Sweep the arm phase from 0 to 2π and track D0 clicks.'
            : 'Send one photon into each input. Vary arrival delay from −5σ to +5σ and count split pairs. σ is the width of the Gaussian overlap curve.'}</p>
          <div className="lab-form-grid">
            {controls.map(([key,label,min,max,step])=><label className="field" key={key}>
              <span>{label}</span>
              <input type="number" required min={min} max={max} step={step}
                value={Number.isFinite(config[key]) ? config[key] : ''}
                onChange={e=>setConfig({...config,[key]:e.target.valueAsNumber})}/>
            </label>)}
          </div>
          <button type="submit" className="button primary"><Play size={14}/>Run photon scan</button>
        </fieldset>
      </form>
      {run?.result ? <Scan key={run.id} run={run} config={config}/> :
        <section className="panel empty-results"><Waves size={28}/>
          <h3>{single ? 'Where does the photon go?' : 'When do both photons leave together?'}</h3>
          <p>{single ? 'With balanced splitters and full coherence, phase π sends every photon to D0.'
            : 'At a balanced splitter, identical photons arriving together always bunch. Set peak overlap to zero to recover independent arrivals.'}</p>
        </section>}
    </div>
  </>;
}
