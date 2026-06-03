interface ScoreBarProps {
  value: number
  max?: number
  showLabel?: boolean
  size?: 'sm' | 'md'
}

function getColor(pct: number) {
  if (pct >= 0.8) return 'bg-emerald-400'
  if (pct >= 0.6) return 'bg-cyan-400'
  if (pct >= 0.4) return 'bg-yellow-400'
  if (pct >= 0.2) return 'bg-orange-400'
  return 'bg-red-400'
}

export default function ScoreBar({ value, max = 100, showLabel = true, size = 'md' }: ScoreBarProps) {
  const pct = Math.min(value / max, 1)
  const color = getColor(pct)
  const h = size === 'sm' ? 'h-1' : 'h-1.5'

  return (
    <div className="flex items-center gap-2">
      <div className={`flex-1 bg-bg-elevated rounded-full overflow-hidden ${h}`}>
        <div
          className={`${color} ${h} rounded-full score-bar-fill`}
          style={{ width: `${pct * 100}%` }}
        />
      </div>
      {showLabel && (
        <span className="text-xs font-mono text-slate-400 w-8 text-right">{value}</span>
      )}
    </div>
  )
}
