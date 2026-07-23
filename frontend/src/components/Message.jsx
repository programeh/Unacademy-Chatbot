import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

export default function Message({ role, content, timestamp }) {
  const isUser = role === 'user'
  const time = timestamp
    ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : ''

  return (
    <div className={`message-row ${isUser ? 'user-row' : 'bot-row'}`}>
      {!isUser && (
        <img
          src="https://static.uacdn.net/production/_next/static/images/Mobile-Logo.svg?q=75&auto=format%2Ccompress&w=48"
          alt="Bot"
          className="avatar bot-avatar"
        />
      )}
      <div className={`bubble ${isUser ? 'user-bubble' : 'bot-bubble'}`}>
        {isUser ? (
          <div className="bubble-text">{content}</div>
        ) : (
          <div className="bubble-text md-body">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
          </div>
        )}
        {time && <div className="bubble-time">{time}</div>}
      </div>
      {isUser && (
        <div className="avatar user-avatar">U</div>
      )}
    </div>
  )
}
