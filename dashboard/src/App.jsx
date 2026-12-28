import { useEffect, useState } from 'react'
import Chapter from './components/Chapter'
import Architecture from './components/Architecture'
import ConfidenceSlider from './components/ConfidenceSlider'
import DataExplorer from './components/DataExplorer'
import Hero from './components/Hero'
import Journey from './components/Journey'
import LivePipeline from './components/LivePipeline'
import { Balance, ModelRace } from './components/ModelRace'
import Products from './components/Products'
import RealityCheck from './components/RealityCheck'
import logo from './assets/logo.png'
import { lessons, stability } from './data/project'
import './App.css'

const CHAPTERS = [
  ['start', 'Start'], ['journey', 'Journey'], ['data', 'Data'], ['models', 'Models'], ['truth', 'The truth'],
  ['final', 'Final model'], ['live', 'Try it'], ['arch', 'Architecture'], ['products', 'Products'], ['lessons', 'Lessons']
]

const go = (index) => document.getElementById(CHAPTERS[index]?.[0])?.scrollIntoView()

function useCurrentChapter() {
  const [current, setCurrent] = useState(0)
  useEffect(() => {
    const update = () => {
      const middle = innerHeight / 2
      const index = CHAPTERS.findLastIndex(([id]) => document.getElementById(id).getBoundingClientRect().top <= middle)
      setCurrent(Math.max(0, index))
    }
    update()
    addEventListener('scroll', update, { passive: true })
    return () => removeEventListener('scroll', update)
  }, [])
  return current
}

function App() {
  const current = useCurrentChapter()

  // Arrow keys change the chapter, like the slides of the presentation
  useEffect(() => {
    const onKey = (e) => {
      if (e.target.closest('input, [role=tablist]')) return
      if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); go(current + 1) }
      if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); go(current - 1) }
    }
    addEventListener('keydown', onKey)
    return () => removeEventListener('keydown', onKey)
  }, [current])

  return (
    <>
      <div className="progress" style={{ width: `${((current + 1) / CHAPTERS.length) * 100}%` }} />
      <main>
        <Hero onStart={() => go(1)} onTry={() => go(6)} />

        <Chapter id="journey" tag="The journey" title="Five weeks, one step harder each time" text="From one language to two, then both in the same sentence. Choose a week.">
          <Journey />
        </Chapter>

        <Chapter id="data" tag="The data" title="One public dataset, eight that I generated" text="I found no public data for Arabic and mixed expenses, so I generated it. Choose a dataset to read real rows.">
          <DataExplorer />
        </Chapter>

        <Chapter id="models" tag="The models" title="Twelve models on the same English data" text="380K records, the same features, the same split.">
          <div className="two wide-left"><div><ModelRace /></div><Balance /></div>
        </Chapter>

        <Chapter id="truth" tag="The turning point" title="When 100% is a red flag" text="The scores were perfect, but real sentences failed. So every model was tested again, on sentences that no script generated.">
          <RealityCheck />
        </Chapter>

        <Chapter id="final" tag="The final model" title="Realistic, stable, and honest about doubt" text="It reads whole words and parts of words, so dialect and typos hurt less.">
          <div className="two">
            <div className="facts">
              {stability.map(([value, label, note], i) => (
                <div key={label} style={{ '--i': i }}><b>{value}</b><div><strong>{label}</strong><span>{note}</span></div></div>
              ))}
            </div>
            <ConfidenceSlider />
          </div>
        </Chapter>

        <Chapter id="live" tag="Live" title="Watch one sentence go through" text="Type it, say it, or choose an example. Qwen checks the spelling of unknown words, our model chooses the category, and a second LLM helps only when the model is less than 70% sure.">
          <LivePipeline />
        </Chapter>

        <Chapter id="arch" tag="Architecture" title="How the system fits together" text="One API and one model behind every product. The LLMs only help where our model is unsure.">
          <Architecture />
        </Chapter>

        <Chapter id="products" tag="The products" title="One model, five ways to use it">
          <Products />
        </Chapter>

        <Chapter id="lessons" tag="What I learned" title="Three lessons">
          <ol className="lessons">
            {lessons.map(([title, text], i) => <li key={title} style={{ '--i': i }}><h3>{title}</h3><p>{text}</p></li>)}
          </ol>
          <p className="next"><b>Next step:</b> collect real sentences from users. I also wrote the test sentences and the training words with help from an AI, so real users may give lower results.</p>
          <div className="brand end"><img src={logo} alt="VioletPro, Designed To Last" /><div><b>Reem Osama Said</b><span>VioletPro AI & ML internship, 2026</span></div></div>
        </Chapter>
      </main>

      <nav className="nav" aria-label="Chapters">
        <button onClick={() => go(current - 1)} disabled={current === 0}>Back</button>
        <div className="dots">
          {CHAPTERS.map(([id, label], i) => <a key={id} href={`#${id}`} aria-current={i === current || undefined}>{label}</a>)}
        </div>
        <span className="count">{current + 1} / {CHAPTERS.length}</span>
        <button onClick={() => go(current + 1)} disabled={current === CHAPTERS.length - 1}>Next</button>
      </nav>
    </>
  )
}

export default App
