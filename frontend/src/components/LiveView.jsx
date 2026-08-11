import { useState } from 'react'
import Dial from './Dial'
import HistoryTable from './HistoryTable'

const VIDEO_FEED_URL = 'http://127.0.0.1:8000/video_feed'

const STATUS_LABEL = { NORMAL: 'NORMAL', WARNING: 'WARNING', CRITICAL: 'CRITICAL' }

function LiveView({ data, history }) {
  const [videoKey, setVideoKey] = useState(0)
  const score = data ? data.fused_score : 0
  const status = data ? data.status : 'WAITING'
  const badgeClass = 'badge badge-' + status
  const badgeText = data ? STATUS_LABEL[status] || status : 'WAITING'

  return (
    <>
      <div className="grid-top">
        <div className="video-panel">
          <img
            src={VIDEO_FEED_URL + '?t=' + videoKey}
            onError={() => setTimeout(() => setVideoKey((k) => k + 1), 2000)}
            alt="Live camera feed"
          />
          <span className="live-badge">
            <span className="dot"></span>LIVE
          </span>
          <div className="video-caption">
            Live camera — /video_feed
            {data && data.machine_id && <span className="machine-tag">{data.machine_id}</span>}
          </div>
        </div>

        <div className="hero">
          <Dial score={score} />
          <div className="readout-score">{data ? score.toFixed(1) : '—'}</div>
          <div className="readout-caption">fused priority / 100</div>
          <div className={badgeClass}>{badgeText}</div>
        </div>
      </div>

      <div className="panels">
        <div className="panel">
          <div className="panel-title">Stack light</div>
          <div className="row">
            <span className="k">Detected color</span>
            <span className="v">{data && data.light_color ? data.light_color : '—'}</span>
          </div>
          <div className="row">
            <span className="k">Score</span>
            <span className="v">{data ? data.light_score : '—'}</span>
          </div>
        </div>
        <div className="panel">
          <div className="panel-title">Gauge</div>
          <div className="row">
            <span className="k">Reading</span>
            <span className="v">
              {data && data.gauge_value !== null ? Number(data.gauge_value).toFixed(1) : 'never read'}
            </span>
          </div>
          <div className="row">
            <span className="k">Score</span>
            <span className="v">{data ? data.gauge_score : '—'}</span>
          </div>
        </div>
      </div>

      <div className="history">
        <div className="history-title">
          <span>Recent history</span>
          <span>{history.length} reading(s)</span>
        </div>
        <HistoryTable rows={history} />
      </div>
    </>
  )
}

export default LiveView