import { useState } from 'react'
import { Send, Loader2, AlertCircle, CheckCircle } from 'lucide-react'
import { classifyTransaction } from '../services/api'
import VoiceInput from './VoiceInput'

const percent = (value) => <strong>{(value * 100).toFixed(1)}%</strong>

// What happened between our model and the LLM
const STATUS = {
  not_needed: (r) => <>Our model is {percent(r.confidence)} sure</>,
  confirmed: (r) => <>Our model was only {percent(r.confidence)} sure. The LLM agreed.</>,
  corrected: (r) => <>Our model was not sure ({r.model_category}, {percent(r.confidence)}). The LLM chose this category.</>,
  unavailable: (r) => <>Not sure: {percent(r.confidence)}. The LLM is not available, so please check.</>,
  disabled: (r) => <>Not sure: {percent(r.confidence)}. Please check.</>
}

function ClassifierCard() {
  const [text, setText] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!text.trim() || loading) return

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await classifyTransaction(text.trim())
      setResult(response.data)
    } catch (err) {
      setError(err.message)
      console.error('Classification error:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleVoiceTranscript = (transcript) => {
    setText(transcript)
  }

  const categoryColors = {
    'Food & Dining': '#10b981',
    'Transportation': '#3b82f6',
    'Shopping & Retail': '#f59e0b',
    'Healthcare & Medical': '#ef4444',
    'Utilities & Services': '#8b5cf6',
    'Entertainment & Recreation': '#ec4899',
    'Financial Services': '#06b6d4',
    'Government & Legal': '#f97316',
    'Charity & Donations': '#84cc16',
    'Income': '#22c55e'
  }

  const examples = [
    { text: 'دفعت 100 جنيه في Starbucks', lang: 'Mixed' },
    { text: 'Paid 50 EGP for Uber ride', lang: 'English' },
    { text: 'اشتريت ملابس من زارا', lang: 'Arabic' },
    { text: 'Electricity bill payment', lang: 'English' },
    { text: 'ركبت ميكروباص للجامعة', lang: 'Arabic' },
    { text: 'السباك صلح الحنفية واخد 200', lang: 'Arabic' }
  ]

  return (
    <div className="classifier-card">
      <div className="card-header">
        <h3>Try it</h3>
        <p>Arabic, English or mixed</p>
      </div>

      <form onSubmit={handleSubmit} className="classifier-form">
        <div className="input-group">
          <input
            type="text"
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="e.g., دفعت 100 جنيه في Starbucks"
            disabled={loading}
            className="transaction-input"
            dir="auto"
            aria-label="Expense"
          />
          
          <VoiceInput
            onTranscript={handleVoiceTranscript}
            disabled={loading}
          />
          
          <button
            type="submit"
            disabled={!text.trim() || loading}
            className="submit-btn"
            aria-label="Classify"
          >
            {loading ? (
              <Loader2 size={20} className="spin" />
            ) : (
              <Send size={20} />
            )}
          </button>
        </div>
      </form>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {result && (
        <div className="result-card">
          <div className="result-header">
            <CheckCircle size={24} style={{ color: categoryColors[result.category] }} />
            <h3>Classification Result</h3>
          </div>

          <div className="result-category" style={{ borderColor: categoryColors[result.category] || '#6b7280' }}>
            <div className="category-name">{result.category || 'Unknown'}</div>
            <div className="category-confidence">
              {STATUS[result.llm_status](result)}
            </div>
          </div>

          {result.language && (
            <div className="language-badge">
              Language: <strong>{result.language}</strong>
            </div>
          )}

          {result.corrected_text && result.corrected_text !== result.original_text && (
            <div className="correction-note">
              Spelling corrected: <em>{result.corrected_text}</em>
            </div>
          )}

          {result.top_3_predictions && result.top_3_predictions.length > 0 && (
            <div className="top-predictions">
              <h4>Model scores:</h4>
              {result.top_3_predictions.slice(0, 3).map((pred, idx) => (
                <div key={idx} className="prediction-item">
                  <span>{pred.category}</span>
                  <span className="prediction-confidence">{(pred.confidence * 100).toFixed(1)}%</span>
                </div>
              ))}
            </div>
          )}

          <div className="result-meta">
            <small>Response time: {Math.max(1, Math.round(result.processing_time_ms))}ms</small>
          </div>
        </div>
      )}

      <div className="examples-section">
        <h4>Try Examples:</h4>
        <div className="examples-grid">
          {examples.map((example, idx) => (
            <button
              key={idx}
              onClick={() => setText(example.text)}
              className="example-btn"
              disabled={loading}
            >
              <span className="example-text">{example.text}</span>
              <span className="example-lang">{example.lang}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

export default ClassifierCard
