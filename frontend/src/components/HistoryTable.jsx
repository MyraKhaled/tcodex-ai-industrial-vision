function HistoryTable({ rows }) {
  if (rows.length === 0) {
    return (
      <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: '12.5px', color: 'var(--muted)' }}>
        No data yet — check that the NestJS backend is running on localhost:3000
      </div>
    )
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Time</th>
          <th>Machine</th>
          <th>Light</th>
          <th>Gauge</th>
          <th>Score</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={r.id}>
            <td>{new Date(r.createdAt).toLocaleTimeString()}</td>
            <td>{r.machineId || 'machine-01'}</td>
            <td>{r.lightColor || '—'}</td>
            <td>{r.gaugeValue !== null ? Number(r.gaugeValue).toFixed(1) : '—'}</td>
            <td>{Number(r.fusedScore).toFixed(1)}</td>
            <td>
              <span className={'status-pill badge-' + r.status}>{r.status}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export default HistoryTable