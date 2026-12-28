import { useEffect, useState } from 'react'
import logo from '../assets/logo.png'
import { CATEGORY_COLORS, heroExamples } from '../data/project'

function Hero({ onStart, onTry }) {
  const [index, setIndex] = useState(0)
  const example = heroExamples[index]

  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const timer = setInterval(() => setIndex((i) => (i + 1) % heroExamples.length), 3600)
    return () => clearInterval(timer)
  }, [])

  return (
    <section id="start" className="chapter hero seen">
      <div className="inner">
        <div className="brand">
          <img src={logo} alt="VioletPro, Designed To Last" />
          <div><b>Violet Programming Company</b><span>Tyre, Lebanon. AI & ML internship</span></div>
        </div>
        <div className="hero-grid">
          <div>
            <h1>Smart Expense Classifier</h1>
            <div className="gold-line" />
            <p className="lead">You write or say what you paid for, in Arabic, English or both. It finds the category. This is the story of how it learned to do that honestly.</p>
            <div className="actions">
              <button onClick={onStart}>Start the story</button>
              <button className="quiet" onClick={onTry}>Try it now</button>
            </div>
          </div>
          <div className="machine" key={index}>
            <small>What you write</small>
            <div className="machine-in" dir="auto">{example.raw}</div>
            <small>After spelling correction</small>
            <div className="machine-in second" dir="auto">{example.fixed}</div>
            <small>Category</small>
            <div><span className="pill pop" style={{ background: CATEGORY_COLORS[example.category] }}>{example.category}</span></div>
          </div>
        </div>
        <div className="meta">
          <div><small>Intern</small><b>Reem Osama Said</b></div>
          <div><small>Project</small><b>12 November – 15 December 2026</b></div>
        </div>
      </div>
    </section>
  )
}

export default Hero
