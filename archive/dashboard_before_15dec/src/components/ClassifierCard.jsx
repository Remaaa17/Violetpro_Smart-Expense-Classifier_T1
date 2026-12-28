import { useState } from 'react'
import { Send, Loader2, AlertCircle, CheckCircle } from 'lucide-react'
import { classifyTransaction } from '../services/api'
import VoiceInput from './VoiceInput'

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
      
      // Handle nested response structure
      if (response.success && response.data && response.data.prediction) {
        setResult(response.data.prediction)
      } else if (response.prediction) {
        setResult(response.prediction)
      } else if (response.category) {
        // Direct format
        setResult(response)
      } else {
        throw new Error('Invalid response format')
      }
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
    'Food': '#10b981',
    'Transportation': '#3b82f6',
    'Shopping': '#f59e0b',
    'Healthcare': '#ef4444',
    'Utilities': '#8b5cf6',
    'Entertainment': '#ec4899',
    'Financial': '#06b6d4',
    'Government': '#f97316',
    'Charity': '#84cc16',
    'Income': '#22c55e'
  }

  const examples = [
    { text: 'دفعت 100 جنيه في Starbucks', lang: 'Mixed' },
    { text: 'Paid 50 EGP for Uber ride', lang: 'English' },
    { text: 'اشتريت ملابس من زارا', lang: 'Arabic' },
    { text: 'Electricity bill payment', lang: 'English' }
  ]

  return (
    <div className="classifier-card">
      <div className="card-header">
        <h2>Live Classification</h2>
        <p>Enter or speak your transaction (Arabic, English, or Mixed)</p>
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
          />
          
          <VoiceInput
            onTranscript={handleVoiceTranscript}
            disabled={loading}
          />
          
          <button
            type="submit"
            disabled={!text.trim() || loading}
            className="submit-btn"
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
              Confidence: <strong>{result.confidence ? result.confidence.toFixed(1) : '0.0'}%</strong>
            </div>
          </div>

          {result.language && (
            <div className="language-badge">
              Language: <strong>{result.language}</strong>
            </div>
          )}

          {result.corrected_text && result.corrected_text !== text && (
            <div className="correction-note">
              Spelling corrected: <em>{result.corrected_text}</em>
            </div>
          )}

          {result.top_predictions && result.top_predictions.length > 0 && (
            <div className="top-predictions">
              <h4>Alternative Categories:</h4>
              {result.top_predictions.slice(0, 3).map((pred, idx) => (
                <div key={idx} className="prediction-item">
                  <span>{pred.category}</span>
                  <span className="prediction-confidence">{(pred.confidence * 100).toFixed(1)}%</span>
                </div>
              ))}
            </div>
          )}

          {result.top_3_predictions && result.top_3_predictions.length > 0 && (
            <div className="top-predictions">
              <h4>Alternative Categories:</h4>
              {result.top_3_predictions.slice(0, 3).map((pred, idx) => (
                <div key={idx} className="prediction-item">
                  <span>{pred.category}</span>
                  <span className="prediction-confidence">{(pred.confidence * 100).toFixed(1)}%</span>
                </div>
              ))}
            </div>
          )}

          <div className="result-meta">
            <small>Response time: {result.response_time_ms ? result.response_time_ms.toFixed(0) : result.processing_time_ms ? result.processing_time_ms.toFixed(0) : '< 1'}ms</small>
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
