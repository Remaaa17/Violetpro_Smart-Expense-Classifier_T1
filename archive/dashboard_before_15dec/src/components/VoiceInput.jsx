import { useState, useRef, useEffect } from 'react'
import { Mic, MicOff, Loader2 } from 'lucide-react'

function VoiceInput({ onTranscript, disabled = false }) {
  const [isListening, setIsListening] = useState(false)
  const [error, setError] = useState(null)
  const [interimText, setInterimText] = useState('')
  const recognitionRef = useRef(null)

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
      
      if (SpeechRecognition) {
        const recognition = new SpeechRecognition()
        recognition.continuous = false
        recognition.interimResults = true
        recognition.lang = 'ar-EG' // Arabic Egypt, auto-detects English
        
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
            onTranscript(final)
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
    }
    
    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
    }
  }, [onTranscript])

  const toggleVoiceInput = () => {
    if (!recognitionRef.current) {
      setError('Voice recognition not supported')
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
        disabled={disabled || !recognitionRef.current}
        className={`voice-btn ${isListening ? 'recording' : ''}`}
        title={isListening ? 'Stop recording' : 'Start voice input'}
      >
        {isListening ? (
          <MicOff size={20} />
        ) : (
          <Mic size={20} />
        )}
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
