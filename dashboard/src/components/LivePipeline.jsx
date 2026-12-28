import { useEffect, useRef, useState } from 'react'
import { CATEGORY_COLORS, tryExamples } from '../data/project'
import { classifyTransaction } from '../services/api'
import Bar from './Bar'
import VoiceInput from './VoiceInput'

const percent = (value) => `${(value * 100).toFixed(1)}%`

const HELP = {
  not_needed: ['Not needed', 'Our model is sure enough'],
  confirmed: ['LLM agreed', 'It chose the same category'],
  corrected: ['LLM corrected it', 'It chose another category'],
  unclear: ['Not clear', 'It does not say what you paid for'],
  unavailable: ['LLM not available', 'The language models were used'],
  disabled: ['LLM is off', 'The language models were used']
}

const spelling = (r) => {
  if (r.corrections_made.length) return [r.corrections_made.join(', '), r.spelling_source === 'llm' ? 'Fixed by the Qwen LLM' : 'Fixed without an LLM']
  if (r.corrected_text !== r.original_text) return [r.corrected_text, 'Fixed by the fallback LLM']
  return ['No change', 'No mistake found']
}

// What each step did to this sentence
const steps = (r) => [
  ['Text', r.original_text, 'What you wrote or said'],
  ['Spelling', ...spelling(r)],
  ['Language', r.language, 'Arabic, English or code-switched'],
  r.category ? ['Our model', r.model_category, `${percent(r.confidence)} sure`] : ['Our model', 'No clear category', 'Not enough information'],
  ['Help', ...HELP[r.llm_status]],
  ['Answer', r.category ?? 'More details needed', `${Math.max(1, Math.round(r.processing_time_ms))} ms in total`]
]

function LivePipeline() {
  const [text, setText] = useState('')
  const [expenses, setExpenses] = useState([])
  const [chosen, setChosen] = useState(0)
  const [shown, setShown] = useState(0)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const input = useRef(null)
  const result = expenses[chosen]

  // Light the steps one after the other
  useEffect(() => {
    if (!result || shown >= 6) return
    const fast = matchMedia('(prefers-reduced-motion: reduce)').matches
    const timer = setTimeout(() => setShown(fast ? 6 : shown + 1), fast ? 0 : 380)
    return () => clearTimeout(timer)
  }, [result, shown])

  const classify = async (sentence, voice = false) => {
    if (!sentence.trim() || busy) return
    setBusy(true)
    setError('')
    setExpenses([])
    setChosen(0)
    setShown(0)
    try {
      setExpenses((await classifyTransaction(sentence.trim(), voice)).expenses)
    } catch (err) {
      setError(err instanceof TypeError ? 'The API does not answer. Start it, then try again.' : err.message)
    } finally {
      setBusy(false)
    }
  }

  const use = (sentence, voice = false) => {
    setText(sentence)
    classify(sentence, voice)
  }

  return (
    <div className="live">
      <form onSubmit={(e) => { e.preventDefault(); classify(text) }}>
        <input ref={input} value={text} onChange={(e) => setText(e.target.value)} dir="auto" maxLength={500} aria-label="Expense" placeholder="Paid 50 EGP for Uber / دفعت فاتورة الكهرباء" />
        <VoiceInput onTranscript={(sentence) => use(sentence, true)} disabled={busy} />
        <button type="submit" disabled={!text.trim() || busy}>Classify</button>
      </form>
      {result && !result.category && (
        <div className="ask swap" role="alert" dir="auto">
          <p>{result.message}</p>
          <button type="button" onClick={() => input.current.focus()}>{['arabic', 'code-switched'].includes(result.language) ? 'أضف التفاصيل' : 'Add details'}</button>
        </div>
      )}
      <div className="chips">
        {tryExamples.map((sentence) => <button key={sentence} className="chip" dir="auto" onClick={() => use(sentence)}>{sentence}</button>)}
      </div>
      {error && <p className="error" role="alert">{error}</p>}

      {expenses.length > 1 && (
        <div role="group" aria-label="Expenses found">
          <p><b>{expenses.length} expenses found.</b> Choose one to see its steps.</p>
          <div className="chips">
            {expenses.map((expense, i) => (
              <button key={i} className="chip" dir="auto" aria-pressed={i === chosen} onClick={() => { setChosen(i); setShown(6) }}>
                {expense.original_text}
                <span className="pill" dir="ltr" style={{ background: CATEGORY_COLORS[expense.category] }}>{expense.category}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      <ol className="flow" aria-live="polite">
        {(result ? steps(result) : [['Text'], ['Spelling'], ['Language'], ['Our model'], ['Help'], ['Answer']]).map(([name, value, detail], i) => {
          const on = result && i < shown
          const skipped = name === 'Help' && result?.llm_status === 'not_needed'
          return (
            <li key={name} className={`${on ? 'on' : ''} ${skipped ? 'skipped' : ''} ${name === 'Answer' ? (result && !result.category ? 'stopped' : 'answer') : ''}`}>
              <b>{name}</b>
              <strong dir="auto">{on ? value : ' '}</strong>
              <span>{on ? detail : ' '}</span>
            </li>
          )
        })}
      </ol>

      {result?.category && shown >= 6 && (
        <div className="outcome swap">
          <span className="pill big" style={{ background: CATEGORY_COLORS[result.category] }}>{result.category}</span>
          <div>
            {result.top_3_predictions.map((p, i) => (
              <Bar key={p.category} index={i} gold={i === 0} name={p.category} width={p.confidence * 100} value={percent(p.confidence)} />
            ))}
            <p className="note">How sure our own model is about its first three choices.</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default LivePipeline
