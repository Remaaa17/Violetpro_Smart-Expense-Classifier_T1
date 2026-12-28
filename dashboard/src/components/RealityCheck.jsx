import { useState } from 'react'
import { generations } from '../data/project'

// The turning point of the story: the same models, before and after an honest test
function RealityCheck() {
  const [real, setReal] = useState(false)
  return (
    <div className={`reality ${real ? 'real' : ''}`}>
      <div className="columns">
        {generations.map((g, i) => {
          const value = real ? g.handwritten : g.generated
          return (
            <div className="column" key={g.name} style={{ '--i': i }}>
              <div className="column-track">
                {real && <div className="ghost" style={{ height: `${g.generated}%` }} title={`Generated test: ${g.generated}%`} />}
                <div className={`column-fill ${i === generations.length - 1 ? 'gold' : ''}`} style={{ height: `${value}%` }}><b>{value}%</b></div>
              </div>
              <span>{g.name}</span>
            </div>
          )
        })}
      </div>
      <div className="reality-side">
        <p className="verdict swap" key={real}>
          {real
            ? 'The best English model fell to 27.6%. It knew shop names, not the way people talk. Much more varied training data closed most of the gap.'
            : 'On their own generated tests, almost every model looks finished. Is it true?'}
        </p>
        <button onClick={() => setReal(!real)}>{real ? 'Back to the generated tests' : 'Test on 199 new sentences'}</button>
        <p className="note">{real ? 'Dashed outline: the score on the generated test. The test sentences were locked before the final model was trained. The code-switched model knows only 7 of the 10 categories.' : 'Each model on a test generated like its training data.'}</p>
      </div>
    </div>
  )
}

export default RealityCheck
