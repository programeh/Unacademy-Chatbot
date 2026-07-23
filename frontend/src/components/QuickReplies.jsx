export default function QuickReplies({ replies, onSelect }) {
  if (!replies || replies.length === 0) return null

  return (
    <div className="quick-replies">
      {replies.map((reply) => (
        <button
          key={reply}
          className="quick-reply-chip"
          onClick={() => onSelect(reply)}
        >
          {reply}
        </button>
      ))}
    </div>
  )
}
