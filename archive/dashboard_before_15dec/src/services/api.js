const API_BASE_URL = '/api'

export const classifyTransaction = async (text) => {
  const response = await fetch(`${API_BASE_URL}/v1/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      text: text,
      enable_spelling_correction: true
    })
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Classification failed')
  }

  return response.json()
}

export const batchClassify = async (transactions) => {
  const response = await fetch(`${API_BASE_URL}/v1/batch-predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      texts: transactions
    })
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || 'Batch classification failed')
  }

  return response.json()
}

export const getCategories = async () => {
  const response = await fetch(`${API_BASE_URL}/v1/categories`)
  
  if (!response.ok) {
    throw new Error('Failed to fetch categories')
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
