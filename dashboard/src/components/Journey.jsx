import { useState } from 'react'
import { weeks } from '../data/project'

function Journey() {
  const [active, setActive] = useState(0)
  const week = weeks[active]
  return (
    <>
      <div className="path" role="tablist" aria-label="Weeks">
        {weeks.map((w, i) => (
          <button key={w.title} role="tab" aria-selected={i === active} className={i <= active ? 'done' : ''} style={{ '--i': i }} onClick={() => setActive(i)}>
            <i>{i + 1}</i><b>{w.title}</b><span>{w.dates}</span>
          </button>
        ))}
      </div>
      <div className="week swap" key={active}>
        <ul>{week.did.map((item) => <li key={item}>{item}</li>)}</ul>
        <div>
          <small>From this week</small>
          <div className="machine-in" dir="auto">{week.sample}</div>
          <p className="result">{week.result}</p>
        </div>
      </div>
    </>
  )
}

export default Journey
