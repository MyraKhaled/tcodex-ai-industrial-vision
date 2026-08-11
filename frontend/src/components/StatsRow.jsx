function StatsRow({ history, apiConnected, backendConnected }) {
  const criticalCount = history.filter((r) => r.status === 'CRITICAL').length

  return (
    <div className="stats-row">
      <div className="stat-card">
        <div className="stat-label">Readings logged</div>
        <div className="stat-value">{history.length}</div>
      </div>
      <div className="stat-card">
        <div className="stat-label">Critical alerts</div>
        <div className="stat-value" style={{ color: criticalCount > 0 ? 'var(--red)' : 'var(--text)' }}>
          {criticalCount}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-label">Vision pipeline</div>
        <div className="stat-value" style={{ fontSize: '15px', color: apiConnected ? 'var(--green)' : 'var(--red)' }}>
          {apiConnected ? 'Online' : 'Offline'}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-label">Backend / MongoDB</div>
        <div className="stat-value" style={{ fontSize: '15px', color: backendConnected ? 'var(--green)' : 'var(--red)' }}>
          {backendConnected ? 'Online' : 'Offline'}
        </div>
      </div>
    </div>
  )
}

export default StatsRow