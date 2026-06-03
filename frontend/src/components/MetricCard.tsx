import { type LucideIcon } from 'lucide-react'
import { useEffect, useState } from 'react'

interface MetricCardProps {
  label: string
  value: number
  suffix?: string
  icon: LucideIcon
  color: 'cyan' | 'purple' | 'green' | 'yellow'
  decimals?: number
}

const colorMap = {
  cyan:   { icon: 'text-accent-cyan',   glow: 'glow-cyan',   border: 'border-accent-cyan/20',   bg: 'bg-accent-cyan/10' },
  purple: { icon: 'text-accent-purple', glow: 'glow-purple', border: 'border-accent-purple/20', bg: 'bg-accent-purple/10' },
  green:  { icon: 'text-accent-green',  glow: 'glow-green',  border: 'border-accent-green/20',  bg: 'bg-accent-green/10' },
  yellow: { icon: 'text-accent-yellow', glow: 'glow-yellow', border: 'border-accent-yellow/20', bg: 'bg-accent-yellow/10' },
}

function useCountUp(target: number, decimals: number) {
  const [val, setVal] = useState(0)
  useEffect(() => {
    let start = 0
    const steps = 40
    const step = target / steps
    const timer = setInterval(() => {
      start += step
      if (start >= target) { setVal(target); clearInterval(timer) }
      else setVal(start)
    }, 20)
    return () => clearInterval(timer)
  }, [target])
  return val.toFixed(decimals)
}

export default function MetricCard({ label, value, suffix = '', icon: Icon, color, decimals = 0 }: MetricCardProps) {
  const { icon, glow, border, bg } = colorMap[color]
  const displayed = useCountUp(value, decimals)

  return (
    <div className={`card ${glow} border ${border} animate-slide-up flex flex-col gap-4`}>
      <div className="flex items-start justify-between">
        <div className={`p-2.5 rounded-lg ${bg}`}>
          <Icon className={`w-5 h-5 ${icon}`} />
        </div>
        <span className="text-xs text-slate-500 font-medium uppercase tracking-wider">{label}</span>
      </div>
      <div>
        <p className={`text-3xl font-bold font-mono ${icon}`}>
          {displayed}<span className="text-lg ml-1 text-slate-400">{suffix}</span>
        </p>
      </div>
    </div>
  )
}
