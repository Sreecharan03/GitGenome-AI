type Priority = 'High' | 'Medium' | 'Low'
type Uniqueness = 'Common' | 'Moderately Unique' | 'Highly Unique' | 'Exceptional'

export function PriorityBadge({ priority }: { priority: Priority }) {
  const cls = {
    High:   'badge-high',
    Medium: 'badge-medium',
    Low:    'badge-low',
  }[priority]
  return <span className={cls}>{priority}</span>
}

export function UniquenessBadge({ level }: { level: Uniqueness }) {
  const cls = {
    Exceptional:        'badge-exceptional',
    'Highly Unique':    'badge-highly-unique',
    'Moderately Unique':'badge-moderately',
    Common:             'badge-common',
  }[level] ?? 'badge-common'
  return <span className={cls}>{level}</span>
}

export function DomainTag({ name }: { name: string }) {
  return (
    <span className="inline-flex px-1.5 py-0.5 rounded text-xs bg-bg-elevated border border-border text-slate-400">
      {name}
    </span>
  )
}
