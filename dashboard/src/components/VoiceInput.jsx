import { useState, useRef, useEffect } from 'react'
import { Mic, MicOff } from 'lucide-react'

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition

// The browser listens for one language at a time, so the user picks it.
const LANGUAGES = [
  { code: 'ar-EG', label: 'ع', name: 'Arabic' },
  { code: 'en-US', label: 'EN', name: 'English' }
]

function VoiceInput({ onTranscript, disabled = false }) {
  const [isListening, setIsListening] = useState(false)
  const [error, setError] = useState(null)
  const [interimText, setInterimText] = useState('')
  const [lang, setLang] = useState('ar-EG')
  const recognitionRef = useRef(null)
  const onTranscriptRef = useRef(onTranscript)
  onTranscriptRef.current = onTranscript

  useEffect(() => {
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition()
      recognition.continuous = false
      recognition.interimResults = true
      recognition.lang = lang
  
      recognition.onstart = () => {
        setIsListening(true)
        setError(null)
        setInterimText('')
      }
  
      recognition.onresult = (event) => {
        let interim = ''
        let final = ''

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript
          if (event.results[i].isFinal) {
            final += transcript
          } else {
            interim += transcript
          }
        }

        if (final) {
          onTranscriptRef.current(final)
          setInterimText('')
        } else {
          setInterimText(interim)
        }
      }
  
      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error)
        setIsListening(false)
        setInterimText('')
    
        if (event.error === 'not-allowed') {
          setError('Microphone access denied')
        } else if (event.error === 'no-speech') {
          setError('No speech detected')
        } else if (event.error === 'audio-capture') {
          setError('No microphone found')
        } else if (event.error === 'network') {
          setError('Voice needs an internet connection')
        } else if (event.error === 'aborted') {
          setError(null) // User stopped manually
        } else {
          setError('Voice recognition error')
        }
      }
  
      recognition.onend = () => {
        setIsListening(false)
        setInterimText('')
      }
  
      recognitionRef.current = recognition
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort()
      }
    }
  }, [lang])

  const toggleVoiceInput = () => {
    if (!recognitionRef.current) {
      setError('Voice input needs Chrome or Edge')
      return
    }
    
    if (isListening) {
      recognitionRef.current.stop()
    } else {
      setError(null)
      setInterimText('')
      try {
        recognitionRef.current.start()
      } catch (err) {
        setError('Failed to start recording')
      }
    }
  }

  return (
    <div className="voice-input-container">
      <button
        type="button"
        onClick={toggleVoiceInput}
        disabled={disabled}
        aria-label={isListening ? 'Stop recording' : 'Start voice input'}
        className={`voice-btn ${isListening ? 'recording' : ''}`}
        title={isListening ? 'Stop recording' : 'Start voice input'}
      >
        {isListening ? (
          <MicOff size={20} />
        ) : (
          <Mic size={20} />
        )}
      </button>

      <button
        type="button"
        onClick={() => setLang(lang === 'ar-EG' ? 'en-US' : 'ar-EG')}
        disabled={disabled || isListening}
        className="voice-lang-btn"
        title="Voice language: click to switch"
        aria-label={`Voice language: ${LANGUAGES.find(l => l.code === lang).name}. Click to switch`}
      >
        {LANGUAGES.find(l => l.code === lang).label}
      </button>

      {error && (
        <div className="voice-error">
          <small>{error}</small>
        </div>
      )}

      {interimText && (
        <div className="interim-text">
          <small>Listening: {interimText}...</small>
        </div>
      )}
    </div>
  )
}

export default VoiceInput
