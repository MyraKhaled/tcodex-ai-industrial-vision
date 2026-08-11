function Dial({ score }) {
  const angle = (score / 100) * 180 - 90
  return (
    <div className="dial-wrap">
      <svg viewBox="0 0 190 105" width="190" height="105">
        <path d="M 11 93 A 84 84 0 0 1 69 17" fill="none" stroke="var(--green)" strokeWidth="11" strokeLinecap="round" />
        <path d="M 69 17 A 84 84 0 0 1 121 17" fill="none" stroke="var(--amber)" strokeWidth="11" strokeLinecap="round" />
        <path d="M 121 17 A 84 84 0 0 1 179 93" fill="none" stroke="var(--red)" strokeWidth="11" strokeLinecap="round" />
        <g className="needle" style={{ transform: `rotate(${angle}deg)` }}>
          <line x1="95" y1="93" x2="95" y2="20" stroke="var(--text)" strokeWidth="2.5" strokeLinecap="round" />
          <circle cx="95" cy="93" r="5.5" fill="var(--text)" />
        </g>
      </svg>
      <div className="dial-label">Fused score</div>
    </div>
  )
}

export default Dial