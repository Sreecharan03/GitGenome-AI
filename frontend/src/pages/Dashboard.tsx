import { useQuery } from '@tanstack/react-query'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'
import { FolderGit2, Trophy, Brain, Star } from 'lucide-react'
import { portfolioApi, analysisApi } from '../api/client'
import { useUser } from '../context/UserContext'
import MetricCard from '../components/MetricCard'
import ScoreBar from '../components/ScoreBar'
import { PriorityBadge, UniquenessBadge } from '../components/Badge'

const CHART_COLORS = [
  '#00d4ff','#a855f7','#10b981','#f59e0b','#ef4444',
  '#38bdf8','#818cf8','#34d399','#fbbf24','#f87171',
]

const TooltipStyle = {
  contentStyle: { background: '#0f0f1a', border: '1px solid #1e1e30', borderRadius: 8, fontSize: 12 },
  labelStyle: { color: '#94a3b8' },
  itemStyle: { color: '#e2e8f0' },
  cursor: { fill: 'rgba(255,255,255,0.03)' },
}

export default function Dashboard() {
  const { currentUser } = useUser()
  const u = currentUser

  const { data: summary } = useQuery({ queryKey: ['summary', u], queryFn: () => portfolioApi.getSummary(u), refetchInterval: 30000 })
  const { data: domains } = useQuery({ queryKey: ['domains', u], queryFn: () => portfolioApi.getDomains(u) })
  const { data: topProjects } = useQuery({ queryKey: ['top-projects', u], queryFn: () => portfolioApi.getTopProjects(10, u) })
  const { data: allAnalyses } = useQuery({ queryKey: ['analyses', u], queryFn: () => analysisApi.getAll(200, u) })
  const { data: resumeProjects } = useQuery({ queryKey: ['resume', u], queryFn: () => portfolioApi.getResumeProjects(6, u) })

  // Aggregate tech stack counts
  const techCounts: Record<string, number> = {}
  allAnalyses?.forEach(a => a.tech_stack.forEach(t => { techCounts[t] = (techCounts[t] ?? 0) + 1 }))
  const topTech = Object.entries(techCounts).sort((a, b) => b[1] - a[1]).slice(0, 12)
    .map(([name, count]) => ({ name, count }))

  const topDomains = (domains ?? []).slice(0, 12)

  return (
    <div className="p-6 space-y-6 animate-fade-in">

      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Portfolio Intelligence</h1>
        <p className="text-sm text-slate-500 mt-1">AI-powered analysis of your GitHub portfolio</p>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-4 gap-4">
        <MetricCard label="Total Projects"     value={summary?.total_projects ?? 0}           icon={FolderGit2} color="cyan"   />
        <MetricCard label="High Priority"      value={summary?.high_priority_projects ?? 0}    icon={Trophy}     color="green"  />
        <MetricCard label="Avg Complexity"     value={summary?.average_complexity ?? 0}        icon={Brain}      color="purple" decimals={1} suffix="/ 10" />
        <MetricCard label="Avg Resume Score"   value={summary?.average_resume_score ?? 0}      icon={Star}       color="yellow" decimals={1} suffix="/ 100" />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-2 gap-4">

        {/* Domain Distribution */}
        <div className="card">
          <h2 className="text-sm font-semibold text-slate-300 mb-4">Domain Distribution</h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={topDomains} layout="vertical" margin={{ left: 0, right: 24 }}>
              <XAxis type="number" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
              <YAxis type="category" dataKey="domain" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} width={130} />
              <Tooltip {...TooltipStyle} />
              <Bar dataKey="count" radius={[0, 4, 4, 0]} maxBarSize={14}>
                {topDomains.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Tech Stack */}
        <div className="card">
          <h2 className="text-sm font-semibold text-slate-300 mb-4">Top Technologies</h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={topTech} layout="vertical" margin={{ left: 0, right: 24 }}>
              <XAxis type="number" tick={{ fontSize: 11, fill: '#64748b' }} axisLine={false} tickLine={false} />
              <YAxis type="category" dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} width={110} />
              <Tooltip {...TooltipStyle} />
              <Bar dataKey="count" radius={[0, 4, 4, 0]} maxBarSize={14}>
                {topTech.map((_, i) => <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top Projects + Resume Row */}
      <div className="grid grid-cols-5 gap-4">

        {/* Top 10 Ranked */}
        <div className="card col-span-3">
          <h2 className="text-sm font-semibold text-slate-300 mb-4">Top Ranked Projects</h2>
          <div className="space-y-3">
            {(topProjects ?? []).map((p, i) => (
              <div key={p.project_name + i} className="flex items-center gap-3 group">
                <span className="text-xs font-mono text-slate-600 w-5 text-right">{i + 1}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-slate-200 truncate">{p.project_name}</p>
                  <p className="text-xs text-slate-500 truncate">{p.domains.slice(0, 2).join(' · ')}</p>
                </div>
                <div className="w-28 flex-shrink-0">
                  <ScoreBar value={p.overall_score} max={100} size="sm" />
                </div>
                <PriorityBadge priority={p.resume_priority} />
              </div>
            ))}
          </div>
        </div>

        {/* Resume Picks */}
        <div className="card col-span-2">
          <h2 className="text-sm font-semibold text-slate-300 mb-4">Resume Picks</h2>
          <div className="space-y-3">
            {(resumeProjects ?? []).map((p, i) => (
              <div key={p.project_name + i} className="p-3 rounded-lg bg-bg-elevated border border-border hover:border-border-bright transition-colors">
                <div className="flex items-start justify-between gap-2">
                  <p className="text-xs font-semibold text-slate-200 leading-tight">{p.project_name}</p>
                  <UniquenessBadge level={p.uniqueness_level} />
                </div>
                <p className="text-xs text-slate-500 mt-1 line-clamp-2">{p.executive_summary}</p>
                <div className="mt-2">
                  <ScoreBar value={p.resume_worthiness_score} max={100} size="sm" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Complexity Distribution */}
      <div className="card">
        <h2 className="text-sm font-semibold text-slate-300 mb-4">Complexity Distribution Across Portfolio</h2>
        <div className="grid grid-cols-10 gap-1.5">
          {Array.from({ length: 10 }, (_, i) => {
            const score = i + 1
            const count = allAnalyses?.filter(a => a.complexity_score === score).length ?? 0
            const maxCount = Math.max(...(Array.from({ length: 10 }, (_, j) =>
              allAnalyses?.filter(a => a.complexity_score === j + 1).length ?? 0
            )))
            const height = maxCount > 0 ? Math.max((count / maxCount) * 80, count > 0 ? 8 : 2) : 2
            return (
              <div key={score} className="flex flex-col items-center gap-1">
                <span className="text-xs text-slate-400 font-mono">{count}</span>
                <div className="w-full rounded-sm bg-bg-elevated" style={{ height: 80 }}>
                  <div
                    className="w-full rounded-sm transition-all duration-700 bg-accent-cyan/60"
                    style={{ height: height, marginTop: 80 - height }}
                  />
                </div>
                <span className="text-xs text-slate-500">{score}</span>
              </div>
            )
          })}
        </div>
        <p className="text-xs text-slate-600 mt-2 text-center">Complexity Score (1–10)</p>
      </div>

    </div>
  )
}
