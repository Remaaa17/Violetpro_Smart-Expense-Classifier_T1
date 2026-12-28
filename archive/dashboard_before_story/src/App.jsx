import BarChart from './components/BarChart'
import ClassifierCard from './components/ClassifierCard'
import Pipeline from './components/Pipeline'
import Section from './components/Section'
import StatsPanel from './components/StatsPanel'
import { apps, datasets, englishModels, generations, lessons, stability, timeline } from './data/project'
import './App.css'

const MENU = [
  ['demo', 'Live demo'], ['journey', 'Journey'], ['data', 'Data'], ['models', 'Models'],
  ['results', 'Results'], ['architecture', 'Architecture'], ['apps', 'Apps'], ['lessons', 'Lessons']
]

const METRICS = [
  [stability.handwritten, 'Handwritten sentences', '232 sentences nobody generated. Less than 1 point of change over 5 retrainings.'],
  [stability.everyday, 'Hardest set', '100 everyday sentences, mostly Egyptian dialect.'],
  [stability.typo, 'With a typo in every sentence', 'One letter deleted, doubled or swapped.'],
  [stability.whenSure, 'When the model is sure', `It is sure for ${stability.sure} sentences. ${stability.caught} mistakes go to the fallback.`]
]

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <div className="company-info">
            <div className="company-name">Violet Programming Company</div>
            <div className="company-location">Tyre, Lebanon · AI & ML Internship</div>
          </div>
          <div className="project-title">
            <span className="project-label">Project Journey</span>
            <h1>Smart Expense Classifier</h1>
            <p className="project-subtitle">Reads an expense in Arabic, English or both, and finds its category</p>
          </div>
          <div className="intern-info">
            <div className="intern-label">Intern</div>
            <div className="intern-name">Reem Osama Said</div>
            <div className="duration">12 November – 15 December 2026</div>
          </div>
        </div>
      </header>

      <nav className="menu" aria-label="Sections">
        {MENU.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
      </nav>

      <main className="app-main">
        <div className="container">
          <Section id="demo" number="01" title="Live demo" description="Type an expense or say it. Our model answers, and the LLM helps only when the model is not sure.">
            <StatsPanel />
            <ClassifierCard />
          </Section>

          <Section id="journey" number="02" title="The journey" description="Five weeks, from one English model to a system for both languages.">
            <ol className="timeline">
              {timeline.map((week) => (
                <li key={week.title}>
                  <div className="timeline-dates">{week.dates}</div>
                  <div className="arch-card">
                    <h3>{week.title}</h3>
                    <ul className="feature-list">{week.did.map((item) => <li key={item}>{item}</li>)}</ul>
                    <p className="timeline-result">{week.result}</p>
                  </div>
                </li>
              ))}
            </ol>
          </Section>

          <Section id="data" number="03" title="Data" description="One public dataset and seven that I generated from its categories.">
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>Dataset</th><th className="number">Records</th><th>Language</th><th>Used for</th></tr></thead>
                <tbody>
                  {datasets.map((d) => (
                    <tr key={d.name}><td><strong>{d.name}</strong></td><td className="number">{d.records}</td><td>{d.language}</td><td>{d.use}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Section>

          <Section id="models" number="04" title="12 models on the English data" description="Same 380K records and same features for every model.">
            <BarChart
              rows={englishModels.map(([name, accuracy]) => ({ name, accuracy }))}
              series={[{ key: 'accuracy', label: 'Test accuracy', className: 'bar-navy' }]}
              caption="Accuracy on the English test set. The next section shows why this number is not enough."
            />
          </Section>

          <Section id="results" number="05" title="Realistic results" description="Almost every model looked perfect on generated data. Sentences written by hand show the truth.">
            <BarChart
              rows={generations}
              series={[
                { key: 'generated', label: 'Its own generated test', className: 'bar-light' },
                { key: 'handwritten', label: '232 handwritten sentences', className: 'bar-navy' }
              ]}
              caption="The code-switched model knows only 7 of the 10 categories, which lowers its handwritten score."
            />
            <h3 className="sub-title">How stable is the final model?</h3>
            <div className="metrics-grid">
              {METRICS.map(([value, label, note]) => (
                <div className="metric-card" key={label}>
                  <div className="metric-value">{value}</div>
                  <div className="metric-label">{label}</div>
                  <div className="metric-note">{note}</div>
                </div>
              ))}
            </div>
          </Section>

          <Section id="architecture" number="06" title="Architecture" description="Our model answers first. The LLM is the fallback.">
            <Pipeline />
          </Section>

          <Section id="apps" number="07" title="What I built with it">
            <div className="architecture-grid">
              {apps.map((app) => (
                <div className="arch-card" key={app.name}>
                  <h3>{app.name} <span className="tag">{app.tech}</span></h3>
                  <p>{app.text}</p>
                </div>
              ))}
            </div>
          </Section>

          <Section id="lessons" number="08" title="Problems and lessons">
            <div className="table-scroll">
              <table className="data-table">
                <thead><tr><th>Problem</th><th>What I did</th></tr></thead>
                <tbody>
                  {lessons.map((l) => <tr key={l.problem}><td><strong>{l.problem}</strong></td><td>{l.answer}</td></tr>)}
                </tbody>
              </table>
            </div>
            <p className="next-step"><strong>Next step:</strong> collect real sentences from users. The handwritten test is still small.</p>
          </Section>
        </div>
      </main>

      <footer className="app-footer">
        <div className="footer-content">
          <div className="footer-line"><span>Developed by</span><strong>Reem Osama Said</strong><span>·</span><span>VioletPro Internship 2026</span></div>
        </div>
      </footer>
    </div>
  )
}

export default App
