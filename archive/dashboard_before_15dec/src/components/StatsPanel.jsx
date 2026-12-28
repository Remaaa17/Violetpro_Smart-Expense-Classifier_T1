import { useState, useEffect } from 'react'
import { Activity, Zap, Target, Globe } from 'lucide-react'
import { getHealth } from '../services/api'

function StatsPanel() {
  const [health, setHealth] = useState(null)

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const data = await getHealth()
        setHealth(data)
      } catch (error) {
        console.error('Failed to fetch health:', error)
      }
    }

    fetchHealth()
    const interval = setInterval(fetchHealth, 10000) // Update every 10s
    return () => clearInterval(interval)
  }, [])

  const stats = [
    {
      icon: <Activity size={24} />,
      label: 'Model Status',
      value: health?.status === 'healthy' ? 'Online' : 'Offline',
      color: health?.status === 'healthy' ? '#10b981' : '#ef4444'
    },
    {
      icon: <Target size={24} />,
      label: 'Accuracy',
      value: '98.4%',
      color: '#3b82f6'
    },
    {
      icon: <Globe size={24} />,
      label: 'Languages',
      value: 'AR/EN/Mixed',
      color: '#f59e0b'
    },
    {
      icon: <Zap size={24} />,
      label: 'Avg Response',
      value: health?.avg_response_time_ms ? `${Math.round(health.avg_response_time_ms)}ms` : '< 1ms',
      color: '#8b5cf6'
    }
  ]

  return (
    <div className="stats-panel">
      {stats.map((stat, idx) => (
        <div key={idx} className="stat-card">
          <div className="stat-icon" style={{ color: stat.color }}>
            {stat.icon}
          </div>
          <div className="stat-content">
            <div className="stat-label">{stat.label}</div>
            <div className="stat-value" style={{ color: stat.color }}>
              {stat.value}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

export default StatsPanel
