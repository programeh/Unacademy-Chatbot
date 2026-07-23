import { useState, useRef, useEffect } from 'react'
import Message from './Message.jsx'
import QuickReplies from './QuickReplies.jsx'
import { sendMessage } from '../api.js'

const INITIAL_GREETING = {
  role: 'assistant',
  content: `👋 Hi! I'm your Unacademy assistant.

Which exam are you preparing for?
🎯 NEET | JEE | UPSC | SSC | GATE | CLAT | CA | Other

I can help you with plans & pricing, exam info, free classes, account support, and more!`,
  timestamp: Date.now(),
}

const INITIAL_QUICK_REPLIES = ['NEET', 'JEE', 'UPSC', 'SSC', 'GATE', 'Other exam']

export default function ChatWidget({ sessionId }) {
  const [open, setOpen] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const [messages, setMessages] = useState([INITIAL_GREETING])
  const [quickReplies, setQuickReplies] = useState(INITIAL_QUICK_REPLIES)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [goal, setGoal] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    if (open && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, open, loading])

  useEffect(() => {
    if (open && inputRef.current) {
      inputRef.current.focus()
    }
  }, [open])

  const handleSend = async (text) => {
    const trimmed = (text || input).trim()
    if (!trimmed || loading) return

    const userMsg = { role: 'user', content: trimmed, timestamp: Date.now() }
    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setQuickReplies([])
    setLoading(true)

    try {
      const data = await sendMessage({ message: trimmed, sessionId, goal })
      const botMsg = { role: 'assistant', content: data.reply, timestamp: Date.now() }
      setMessages((prev) => [...prev, botMsg])
      setQuickReplies(data.quick_replies || [])

      // Detect goal from reply context
      if (!goal) {
        const lower = trimmed.toLowerCase()
        const goalMap = { neet: 'neet', jee: 'jee', upsc: 'upsc', ssc: 'ssc', gate: 'gate', clat: 'clat', ca: 'ca' }
        for (const [kw, g] of Object.entries(goalMap)) {
          if (lower.includes(kw)) { setGoal(g); break }
        }
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Sorry, I couldn't connect right now. Please try again in a moment.\n\nIf this persists, call us at 1800-XXX-XXXX.`,
          timestamp: Date.now(),
        },
      ])
      setQuickReplies(['Try Again', 'Talk to Counselor'])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const lastBotIndex = [...messages].map((m, i) => ({ m, i })).filter(({ m }) => m.role === 'assistant').at(-1)?.i

  return (
    <>
      {/* Floating button */}
      {!open && (
        <button className="chat-fab" onClick={() => setOpen(true)} aria-label="Open chat">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
          </svg>
          <span className="fab-label">Ask Unacademy</span>
        </button>
      )}

      {/* Chat panel */}
      {open && (
        <div className={`chat-panel ${expanded ? 'chat-panel--expanded' : ''}`}>
          {/* Header */}
          <div className="chat-header">
            <div className="chat-header-info">
              <img src="https://static.uacdn.net/production/_next/static/images/Mobile-Logo.svg?q=75&auto=format%2Ccompress&w=48" alt="Unacademy" className="chat-logo" />
              <div>
                <div className="chat-title">Unacademy Assistant</div>
                <div className="chat-subtitle">Ask me anything • Usually replies instantly</div>
              </div>
            </div>
            <div className="header-actions">
              <button className="expand-btn" onClick={() => setExpanded(e => !e)} aria-label={expanded ? 'Collapse' : 'Expand'}>
                {expanded ? (
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/>
                    <line x1="10" y1="14" x2="3" y2="21"/><line x1="21" y1="3" x2="14" y2="10"/>
                  </svg>
                ) : (
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/>
                    <line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/>
                  </svg>
                )}
              </button>
              <button className="close-btn" onClick={() => setOpen(false)} aria-label="Close chat">✕</button>
            </div>
          </div>

          {/* Messages */}
          <div className="messages-list">
            {messages.map((msg, idx) => (
              <div key={idx}>
                <Message role={msg.role} content={msg.content} timestamp={msg.timestamp} />
                {idx === lastBotIndex && !loading && (
                  <QuickReplies replies={quickReplies} onSelect={(r) => handleSend(r)} />
                )}
              </div>
            ))}

            {loading && (
              <div className="message-row bot-row">
                <img src="https://static.uacdn.net/production/_next/static/images/Mobile-Logo.svg?q=75&auto=format%2Ccompress&w=48" alt="Unacademy" className="avatar bot-avatar" />
                <div className="bubble bot-bubble typing-bubble">
                  <span className="dot" /><span className="dot" /><span className="dot" />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input */}
          <div className="chat-input-area">
            <textarea
              ref={inputRef}
              className="chat-input"
              placeholder="Type your message..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
              disabled={loading}
            />
            <button
              className="send-btn"
              onClick={() => handleSend()}
              disabled={!input.trim() || loading}
              aria-label="Send"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
              </svg>
            </button>
          </div>
        </div>
      )}
    </>
  )
}
