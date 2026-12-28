const API_BASE_URL = '/api'

// Returns {count, expenses}: one sentence can hold several expenses
export const classifyTransaction = async (text, voice = false) => {
  const response = await fetch(`${API_BASE_URL}/v1/predict/multi`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: text,
      use_llm: true,
      voice
    })
  })

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.error || 'Classification failed. Is the API running?')
  }

  return response.json()
}

export const getHealth = async () => {
  const response = await fetch(`${API_BASE_URL}/v1/health`)
  
  if (!response.ok) {
    throw new Error('Health check failed')
  }

  return response.json()
}
