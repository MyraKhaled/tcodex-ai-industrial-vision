import { useState, useEffect } from 'react'
import './App.css'
import Dial from './components/Dial'
import StatsRow from './components/StatsRow'
import LiveView from './components/LiveView'
import HistoryView from './components/HistoryView'
import AboutView from './components/AboutView'

const STATUS_API_URL = 'http://127.0.0.1:8000/status'
const HISTORY_API_URL = 'http://localhost:3000/readings?limit=8'
const HISTORY_FULL_URL = 'http://localhost:3000/readings?limit=50'

function useClock() {
  const [now, setNow] = useState(new Date())
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(id)
  }, [])
  return now
}

function App() {
  const [tab, setTab] = useState('live')
  const [data, setData] = useState(null)
  const [connected, setConnected] = useState(false)
  const [backendConnected, setBackendConnected] = useState(false)
  const [history, setHistory] = useState([])
  const [fullHistory, setFullHistory] = useState([])
  const now = useClock()

  useEffect(() => {
    let cancelled = false

    async function pollStatus() {
      try {
        const res = await fetch(STATUS_API_URL, { cache: 'no-store' })
        const json = await res.json()
        if (!cancelled) { setData(json); setConnected(true) }
      } catch (e) { if (!cancelled) setConnected(false) }
    }

    async function pollHistory() {
      try {
        const res = await fetch(HISTORY_API_URL, { cache: 'no-store' })
        const json = await res.json()
        if (!cancelled) { setHistory(json); setBackendConnected(true) }
      } catch (e) { if (!cancelled) setBackendConnected(false) }
    }

    pollStatus()
    pollHistory()
    const id1 = setInterval(pollStatus, 1500)
    const id2 = setInterval(pollHistory, 4000)
    return () => { cancelled = true; clearInterval(id1); clearInterval(id2) }
  }, [])

  async function refreshFullHistory() {
    try {
      const res = await fetch(HISTORY_FULL_URL, { cache: 'no-store' })
      setFullHistory(await res.json())
    } catch (e) {
      // backend not reachable, ignore silently
    }
  }

  useEffect(() => {
    if (tab === 'history') refreshFullHistory()
  }, [tab])

  return (
    <>
      <nav className="topnav">
        <div className="nav-left">
          <img src="/logo.jpg" alt="TCodex logo" className="nav-logo-img" />
          <div className="nav-title">TCodex Vision</div>
          <div className="nav-tabs">
            <button className={'nav-tab ' + (tab === 'live' ? 'active' : '')} onClick={() => setTab('live')}>
              Live view
            </button>
            <button className={'nav-tab ' + (tab === 'history' ? 'active' : '')} onClick={() => setTab('history')}>
              Full history
            </button>
            <button className={'nav-tab ' + (tab === 'about' ? 'active' : '')} onClick={() => setTab('about')}>
              About
            </button>
          </div>
        </div>
        <div className="nav-right">
          <span className="clock">{now.toLocaleTimeString()}</span>
          <span className="conn">
            <span className={'dot ' + (connected ? 'live' : 'down')}></span>Vision API
          </span>
          <span className="conn">
            <span className={'dot ' + (backendConnected ? 'live' : 'down')}></span>Backend
          </span>
        </div>
      </nav>

      <div className="shell">
        {tab === 'live' && (
          <>
            <div className="page-title">Control panel — line status</div>
            <div className="page-sub">Updated every 1.5s</div>
            <StatsRow history={history} apiConnected={connected} backendConnected={backendConnected} />
            <LiveView data={data} history={history} />
          </>
        )}
        {tab === 'history' && (
          <>
            <div className="page-title">Full history</div>
            <div className="page-sub">Last 50 readings stored in MongoDB</div>
            <HistoryView fullHistory={fullHistory} onRefresh={refreshFullHistory} />
          </>
        )}
        {tab === 'about' && (
          <>
            <div className="page-title">About TCodex</div>
            <div className="page-sub">Company overview and contact details</div>
            <AboutView />
          </>
        )}
      </div>

      <footer className="site">
        <span>© 2026 — Project built as part of a technical internship at <span className="brand">TCodex</span></span>
        <span>Amira Khaled — ISIMG, University of Gabès</span>
      </footer>
    </>
  )
}

export default App