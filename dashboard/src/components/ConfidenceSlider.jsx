import { useState } from 'react'
import { TOTAL, confidence } from '../data/project'

function ConfidenceSlider() {
  const [index, setIndex] = useState(confidence.findIndex(([limit]) => limit === 70))
  const [limit, kept, right] = confidence[index]
  const missed = kept - right
  const asked = TOTAL.sentences - kept
  const caught = TOTAL.mistakes - missed
  return (
    <div className="panel">
      <h3>When should it ask for help?</h3>
      <p>Move the limit. Each square is one handwritten sentence.</p>
      <label className="slider">
        <span>The model must be at least <b>{limit}%</b> sure</span>
        <input type="range" min="0" max={confidence.length - 1} value={index} onChange={(e) => setIndex(+e.target.value)} aria-valuetext={`${limit}%`} />
      </label>
      <div className="squares" role="img" aria-label={`${right} right answers, ${missed} wrong answers, ${asked} sent to the LLM, ${caught} of them mistakes`}>
        {Array.from({ length: TOTAL.sentences }, (_, i) => (
          <i key={i} className={i < right ? 'ok' : i < kept ? 'bad' : i < kept + caught ? 'caught' : 'checked'} />
        ))}
      </div>
      <div className="legend">
        <span><i className="ok" />{right} answered, right</span>
        <span><i className="bad" />{missed} answered, wrong</span>
        <span><i className="caught" />{caught} mistakes stopped in time</span>
        <span><i className="checked" />{asked - caught} right, but checked anyway</span>
      </div>
      <p className="note">
        {limit === 70
          ? 'I chose 70%. The model answers 4 of 5 sentences alone and is right 99% of the time.'
          : limit < 70 ? 'A lower limit asks for help less often, but lets more mistakes through.' : 'A higher limit stops a few more mistakes, but the LLM is called much more often.'}
      </p>
    </div>
  )
}

export default ConfidenceSlider
