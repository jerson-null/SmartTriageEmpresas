export function Modal({ title, onClose, children }) {
  return (
    <div className="modal-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="modal-box fade-in">
        <div className="modal-title">{title}</div>
        {children}
      </div>
    </div>
  )
}
