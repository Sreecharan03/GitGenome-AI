import { useQuery } from '@tanstack/react-query'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, Tooltip } from 'recharts'
import { portfolioApi, analysisApi } from '../api/client'
import { useUser } from '../context/UserContext'
import ScoreBar from '../components/ScoreBar'

const ROLE_ICONS: Record<string, string> = {
  'ML Engineer': '🤖', 'GenAI Engineer': '✨', 'AI Engineer': '🧠',
  'Data Scientist': '📊', 'Data Engineer': '🔧', 'MLOps Engineer': '⚙️',
  'Computer Vision Engineer': '👁️', 'NLP Engineer': '💬',
  'Software Engineer': '💻', 'Full Stack Engineer': '🌐',
  'Cloud Engineer': '☁️', 'Research Engineer': '🔬',
}

export default function Roles() {
  const { currentUser } = useUser()
  const u = currentUser

  const { data: roles = [], isLoading: rolesLoading } = useQuery({
    queryKey: ['roles', u], queryFn: () => portfolioApi.getRoles(u),
  })
  const { data: allAnalyses = [] } = useQuery({
    queryKey: ['analyses', u], queryFn: () => analysisApi.getAll(200, u),
  })

  const radarData = roles.map(r => ({ role: r.role.replace(' Engineer', ''), score: r.score }))

  // Deduplicate by project_name, keep first occurrence (highest ranked)
  const uniqueAnalyses = allAnalyses.filter(
    (a, idx, arr) => arr.findIndex(x => x.project_name === a.project_name) === idx
  )

  const avgRoleScores = roles.map(r => {
    const scores = uniqueAnalyses.map(a => a.role_scores[r.role] ?? 0)
    const avg = scores.length ? scores.reduce((a, b) => a + b, 0) / scores.length : 0
    return { ...r, avg: Math.round(avg * 10) / 10 }
  })

  return (
    <div className="p-6 space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Role Fit Analysis</h1>
        <p className="text-sm text-slate-500 mt-1">Best project match per target role</p>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Radar */}
        <div className="card col-span-1">
          <h2 className="text-sm font-semibold text-slate-300 mb-4">Portfolio Radar</h2>
          <ResponsiveContainer width="100%" height={280}>
            <RadarChart data={radarData}>
              <PolarGrid stroke="#1e1e30" />
              <PolarAngleAxis dataKey="role" tick={{ fontSize: 9, fill: '#64748b' }} />
              <Radar dataKey="score" stroke="#00d4ff" fill="#00d4ff" fillOpacity={0.15} strokeWidth={2} />
              <Tooltip
                contentStyle={{ background: '#0f0f1a', border: '1px solid #1e1e30', borderRadius: 8, fontSize: 12 }}
                itemStyle={{ color: '#e2e8f0' }}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        {/* Role Grid */}
        <div className="col-span-2 grid grid-cols-2 gap-3">
          {rolesLoading
            ? Array.from({ length: 12 }).map((_, i) => <div key={i} className="card h-24 animate-pulse bg-bg-elevated" />)
            : avgRoleScores.map(r => (
              <div key={r.role} className="card hover:border-border-bright transition-colors group">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-base">{ROLE_ICONS[r.role] ?? '🎯'}</span>
                    <span className="text-xs font-semibold text-slate-300">{r.role}</span>
                  </div>
                  <span className="text-lg font-bold font-mono text-accent-cyan">{r.score}<span className="text-xs text-slate-500">/10</span></span>
                </div>
                <p className="text-xs text-slate-400 truncate mb-2 font-medium">{r.project_name}</p>
                <ScoreBar value={r.score} max={10} size="sm" />
                <p className="text-[10px] text-slate-600 mt-1">Portfolio avg: {r.avg}/10</p>
              </div>
            ))
          }
        </div>
      </div>

      {/* Full role score table */}
      <div className="card">
        <h2 className="text-sm font-semibold text-slate-300 mb-4">All Projects × Role Score Matrix</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr>
                <th className="text-left text-slate-500 font-medium pb-2 pr-4 min-w-[160px]">Project</th>
                {roles.map(r => (
                  <th key={r.role} className="text-center text-slate-500 font-medium pb-2 px-2 whitespace-nowrap">
                    {r.role.replace(' Engineer', '')}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {uniqueAnalyses
                .sort((a, b) => {
                  const sumA = Object.values(a.role_scores).reduce((x, y) => x + y, 0)
                  const sumB = Object.values(b.role_scores).reduce((x, y) => x + y, 0)
                  return sumB - sumA
                })
                .slice(0, 20)
                .map((a, i) => (
                  <tr key={a.project_name + i} className="border-t border-border hover:bg-bg-elevated transition-colors">
                    <td className="py-2 pr-4 text-slate-300 font-medium truncate max-w-[160px]">{a.project_name}</td>
                    {roles.map(r => {
                      const score = a.role_scores[r.role] ?? 0
                      const color = score >= 8 ? 'text-emerald-400' : score >= 6 ? 'text-cyan-400' : score >= 4 ? 'text-yellow-400' : 'text-slate-600'
                      return (
                        <td key={r.role} className={`py-2 px-2 text-center font-mono font-semibold ${color}`}>
                          {score}
                        </td>
                      )
                    })}
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
