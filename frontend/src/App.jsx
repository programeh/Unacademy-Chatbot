import { useState, useEffect } from 'react'
import ChatWidget from './components/ChatWidget.jsx'

function generateSessionId() {
  return 'sess_' + Math.random().toString(36).slice(2) + Date.now().toString(36)
}

const STATS = [
  { value: '50M+', label: 'Active Learners' },
  { value: '1,000+', label: 'Top Educators' },
  { value: '2,000+', label: 'Daily Live Classes' },
  { value: '1B+', label: 'Minutes Watched' },
]

const EXAMS = ['UPSC', 'IIT JEE', 'NEET', 'SSC', 'GATE', 'CLAT', 'CA', 'State PSC']

export default function App() {
  const [sessionId, setSessionId] = useState(null)

  useEffect(() => {
    let id = localStorage.getItem('unacademy_session_id')
    if (!id) {
      id = generateSessionId()
      localStorage.setItem('unacademy_session_id', id)
    }
    setSessionId(id)
  }, [])

  if (!sessionId) return null

  return (
    <>
      <div className="hero">
        {/* Nav */}
        <nav className="nav">
          <div className="nav-logo">
            <img src="https://static.uacdn.net/production/_next/static/images/Mobile-Logo.svg?q=75&auto=format%2Ccompress&w=48" alt="Unacademy" className="logo-mark" />
            <span className="logo-text">Unacademy</span>
          </div>
          <span className="nav-tagline">EDUCATE • ENABLE • EMPOWER</span>
        </nav>

        {/* Hero content */}
        <div className="hero-content">
          <div className="hero-badge">India's Largest Learning Platform</div>
          <h1 className="hero-heading">
            Democratise access to<br />
            <span className="hero-highlight">high quality education</span>
          </h1>
          <p className="hero-sub">
            Learn from India's top educators. Crack your dream exam with structured
            batches, live classes, test series, and personalised doubt support.
          </p>

          {/* Exam chips */}
          <div className="exam-chips">
            {EXAMS.map((e) => (
              <span key={e} className="exam-chip">{e}</span>
            ))}
          </div>
        </div>

        {/* Stats */}
        <div className="stats-bar">
          {STATS.map((s) => (
            <div key={s.label} className="stat-item">
              <span className="stat-value">{s.value}</span>
              <span className="stat-label">{s.label}</span>
            </div>
          ))}
        </div>
      </div>

      {sessionId && <ChatWidget sessionId={sessionId} />}
    </>
  )
}