import HistoryTable from './HistoryTable'

function HistoryView({ fullHistory, onRefresh }) {
  return (
    <div className="history" style={{ marginTop: 0 }}>
      <div className="history-title">
        <span>Full history (MongoDB via NestJS)</span>
        <button className="refresh-btn" onClick={onRefresh}>
          ↻ Refresh
        </button>
      </div>
      <HistoryTable rows={fullHistory} />
    </div>
  )
}

export default HistoryView