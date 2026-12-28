import { useState } from 'react'
import { CATEGORY_COLORS, LANGUAGE_COLORS, datasets } from '../data/project'

const LABELS = { English: 'English', Arabic: 'Arabic', Mixed: 'Both in one sentence', All: 'All three kinds' }

// Log scale from 1,000 records, so the small datasets are still visible
const barWidth = (records) => ((Math.log10(records) - 3) / (Math.log10(datasets[0].records) - 3)) * 100

function DataExplorer() {
  const [active, setActive] = useState(0)
  const data = datasets[active]
  return (
    <div className="two">
      <div>
        <div className="legend">
          {Object.entries(LABELS).map(([key, label]) => <span key={key}><i style={{ background: LANGUAGE_COLORS[key] }} />{label}</span>)}
        </div>
        {datasets.map((d, i) => (
          <button key={d.name} className="bar bar-button" aria-pressed={i === active} onClick={() => setActive(i)}>
            <span className="bar-name">{d.name}</span>
            <span className="track"><span className="fill" style={{ '--w': `${barWidth(d.records)}%`, '--i': i, background: LANGUAGE_COLORS[d.language] }} /></span>
            <em>{d.records.toLocaleString('en-US')}</em>
          </button>
        ))}
        <p className="note">Records in each dataset. The scale is logarithmic.</p>
      </div>
      <div className="panel swap" key={active}>
        <h3>{data.name} {data.final && <span className="pill gold-pill">In the final model</span>}</h3>
        <p>{data.use}</p>
        {data.rows.map(([text, category], i) => (
          <div className="row" key={text} style={{ '--i': i }}>
            <span dir="auto">{text}</span>
            <span className="pill" style={{ background: CATEGORY_COLORS[category] }}>{category}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

export default DataExplorer
