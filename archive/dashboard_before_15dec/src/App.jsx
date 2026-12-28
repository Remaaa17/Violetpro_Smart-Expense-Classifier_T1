import { useState } from 'react'
import ClassifierCard from './components/ClassifierCard'
import StatsPanel from './components/StatsPanel'
import './App.css'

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
            <p className="project-subtitle">A multilingual (English · Arabic · code-switched) transaction classifier with real-time voice input</p>
          </div>
          <div className="intern-info">
            <div className="intern-label">Intern</div>
            <div className="intern-name">Reem Osama Said</div>
            <div className="duration">Duration: 3 weeks · November 2026</div>
          </div>
        </div>
      </header>

      <main className="app-main">
        <div className="container">
          
          {/* Live Demo Section */}
          <section className="demo-section">
            <div className="section-header">
              <span className="section-number">01</span>
              <h2>Live Classification Demo</h2>
              <p className="section-desc">Test the model with voice or text input in English, Arabic, or mixed languages</p>
            </div>
            
            <StatsPanel />
            <ClassifierCard />
          </section>

          {/* Architecture Section */}
          <section className="info-section">
            <div className="section-header">
              <span className="section-number">02</span>
              <h2>System Architecture</h2>
            </div>
            
            <div className="architecture-grid">
              <div className="arch-card">
                <h3>Input Processing</h3>
                <ul className="feature-list">
                  <li>Voice-to-text (Web Speech API)</li>
                  <li>Text normalization</li>
                  <li>Language detection</li>
                  <li>Spelling correction</li>
                </ul>
              </div>

              <div className="arch-card">
                <h3>ML Pipeline</h3>
                <ul className="feature-list">
                  <li>TF-IDF vectorization (5000 features)</li>
                  <li>Logistic Regression classifier</li>
                  <li>Confidence calibration</li>
                  <li>Sub-millisecond inference</li>
                </ul>
              </div>

              <div className="arch-card">
                <h3>Output Generation</h3>
                <ul className="feature-list">
                  <li>Category prediction (10 classes)</li>
                  <li>Confidence scores</li>
                  <li>Alternative predictions</li>
                  <li>Response time tracking</li>
                </ul>
              </div>
            </div>
          </section>

          {/* Results Section */}
          <section className="info-section">
            <div className="section-header">
              <span className="section-number">03</span>
              <h2>Performance Metrics</h2>
            </div>
            
            <div className="metrics-grid">
              <div className="metric-card">
                <div className="metric-value">98.4%</div>
                <div className="metric-label">Test Accuracy</div>
                <div className="metric-note">Logistic Regression on 50K dataset</div>
              </div>

              <div className="metric-card">
                <div className="metric-value">89.4%</div>
                <div className="metric-label">Real-World Accuracy</div>
                <div className="metric-note">Conversational queries (35-point improvement)</div>
              </div>

              <div className="metric-card">
                <div className="metric-value">&lt; 1ms</div>
                <div className="metric-label">Response Time</div>
                <div className="metric-note">Average inference latency</div>
              </div>

              <div className="metric-card">
                <div className="metric-value">266 qps</div>
                <div className="metric-label">Throughput</div>
                <div className="metric-note">Queries per second capacity</div>
              </div>
            </div>
          </section>

          {/* Categories Section */}
          <section className="info-section">
            <div className="section-header">
              <span className="section-number">04</span>
              <h2>Supported Categories</h2>
            </div>
            
            <div className="categories-grid">
              <div className="category-item">Food & Dining</div>
              <div className="category-item">Transportation</div>
              <div className="category-item">Shopping & Retail</div>
              <div className="category-item">Entertainment</div>
              <div className="category-item">Healthcare</div>
              <div className="category-item">Utilities</div>
              <div className="category-item">Financial Services</div>
              <div className="category-item">Government & Fees</div>
              <div className="category-item">Charity & Donations</div>
              <div className="category-item">Income & Revenue</div>
            </div>
          </section>

          {/* Technology Stack */}
          <section className="info-section">
            <div className="section-header">
              <span className="section-number">05</span>
              <h2>Technology Stack</h2>
            </div>
            
            <div className="tech-grid">
              <div className="tech-card">
                <h4>Frontend</h4>
                <p>React 18 · Vite 5 · Web Speech API · Native CSS</p>
              </div>
              <div className="tech-card">
                <h4>Backend</h4>
                <p>FastAPI · Uvicorn · Pydantic · Python 3.8+</p>
              </div>
              <div className="tech-card">
                <h4>Machine Learning</h4>
                <p>Scikit-learn · Logistic Regression · TF-IDF · Joblib</p>
              </div>
              <div className="tech-card">
                <h4>Languages</h4>
                <p>English · Arabic (ar-EG) · Mixed code-switching</p>
              </div>
            </div>
          </section>

        </div>
      </main>

      <footer className="app-footer">
        <div className="footer-content">
          <div className="footer-line">
            <span>Developed by</span>
            <strong>Reem Osama Said</strong>
            <span>·</span>
            <span>VioletPro Internship 2026</span>
          </div>
          <div className="footer-tech">
            Powered by Machine Learning · FastAPI · React
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
