import { useState } from 'react'
import { classShare, models } from '../data/project'
import Bar from './Bar'

const SLOWEST = Math.max(...models.map(([, , seconds]) => seconds))
const duration = (s) => (s < 60 ? `${s} s` : s < 3600 ? `${(s / 60).toFixed(1)} min` : `${(s / 3600).toFixed(1)} h`)

export function ModelRace() {
  const [view, setView] = useState('accuracy')
  const rows = view === 'accuracy' ? models : [...models].sort((a, b) => a[2] - b[2])
  return (
    <>
      <div className="tabs">
        <button aria-pressed={view === 'accuracy'} onClick={() => setView('accuracy')}>Accuracy</button>
        <button aria-pressed={view === 'time'} onClick={() => setView('time')}>Training time</button>
      </div>
      <div className="bars-2" key={view}>
        {rows.map(([name, accuracy, seconds], i) => (
          <Bar key={name} index={i} name={name} gold={name === 'Logistic Regression'}
            width={view === 'accuracy' ? accuracy : Math.max(1, (Math.log10(seconds + 1) / Math.log10(SLOWEST)) * 100)}
            value={view === 'accuracy' ? `${accuracy}%` : duration(seconds)} />
        ))}
      </div>
      <p className="note">
        {view === 'accuracy'
          ? 'Gold is Logistic Regression. It is almost the best, it is fast, and it can say how sure it is. That is why I kept it.'
          : 'Logarithmic scale. Gradient Boosting needed 3.8 hours for a result that Logistic Regression beat in 84 seconds.'}
      </p>
    </>
  )
}

export function Balance() {
  const [balanced, setBalanced] = useState(false)
  return (
    <div className="panel">
      <h3>Fix the imbalance</h3>
      <p>In the 100K dataset, Food had nine times more examples than Income. SMOTE adds synthetic examples to the small classes, in the training part only.</p>
      {classShare.map(([name, share], i) => (
        <Bar key={name} index={i} name={name} gold={balanced} width={((balanced ? 14.3 : share) / 28) * 100} value={`${balanced ? 14.3 : share}%`} />
      ))}
      <button onClick={() => setBalanced(!balanced)}>{balanced ? 'Show the original' : 'Apply SMOTE'}</button>
    </div>
  )
}
