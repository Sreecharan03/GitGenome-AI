import { useState, useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, ChevronUp, ChevronDown, ChevronsUpDown } from 'lucide-react'
import { analysisApi } from '../api/client'
import { useUser } from '../context/UserContext'
import ScoreBar from '../components/ScoreBar'
import { PriorityBadge, UniquenessBadge, DomainTag } from '../components/Badge'
import type { RepositoryAnalysis } from '../types'

type SortKey = 'overall_score' | 'resume_worthiness_score' | 'complexity_score' | 'portfolio_uniqueness_score'
type SortDir = 'asc' | 'desc'

function SortIcon({ active, dir }: { active: boolean; dir: SortDir }) {
  if (!active) return <ChevronsUpDown className="w-3 h-3 text-slate-600" />
  return dir === 'desc'
    ? <ChevronDown className="w-3 h-3 text-accent-cyan" />
    : <ChevronUp className="w-3 h-3 text-accent-cyan" />
}

function SortTh({ label, col, current, dir, onClick }: {
  label: string; col: SortKey; current: SortKey; dir: SortDir; onClick: (c: SortKey) => void
}) {
  return (
    <th
      className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider cursor-pointer hover:text-slate-200 transition-colors whitespace-nowrap select-none"
      onClick={() => onClick(col)}
    >
      <span className="flex items-center gap-1">
        {label}
        <SortIcon active={current === col} dir={dir} />
      </span>
    </th>
  )
}

export default function Repositories() {
  const { currentUser } = useUser()
  const [query, setQuery] = useState('')
  const [priorityFilter, setPriorityFilter] = useState<string>('All')
  const [sortKey, setSortKey] = useState<SortKey>('overall_score')
  const [sortDir, setSortDir] = useState<SortDir>('desc')
  const [selected, setSelected] = useState<RepositoryAnalysis | null>(null)

  const { data = [], isLoading } = useQuery({
    queryKey: ['analyses-full', currentUser],
    queryFn: () => analysisApi.getAll(200, currentUser),
  })

  const handleSort = (col: SortKey) => {
    if (col === sortKey) setSortDir(d => d === 'desc' ? 'asc' : 'desc')
    else { setSortKey(col); setSortDir('desc') }
  }

  const filtered = useMemo(() => {
    let rows = [...data]
    if (query) {
      const q = query.toLowerCase()
      rows = rows.filter(r =>
        r.project_name.toLowerCase().includes(q) ||
        r.domains.some(d => d.toLowerCase().includes(q)) ||
        r.tech_stack.some(t => t.toLowerCase().includes(q)) ||
        r.skills.some(s => s.toLowerCase().includes(q))
      )
    }
    if (priorityFilter !== 'All') rows = rows.filter(r => r.resume_priority === priorityFilter)
    rows.sort((a, b) => {
      const av = a[sortKey] ?? 0, bv = b[sortKey] ?? 0
      return sortDir === 'desc' ? bv - av : av - bv
    })
    return rows
  }, [data, query, priorityFilter, sortKey, sortDir])

  return (
    <div className="flex h-full">
      {/* Table panel */}
      <div className="flex-1 flex flex-col min-w-0 p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Repositories</h1>
            <p className="text-sm text-slate-500 mt-0.5">{filtered.length} of {data.length} projects</p>
          </div>
          <div className="flex items-center gap-2">
            {['All', 'High', 'Medium', 'Low'].map(p => (
              <button
                key={p}
                onClick={() => setPriorityFilter(p)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  priorityFilter === p
                    ? 'bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30'
                    : 'text-slate-400 border border-border hover:border-border-bright hover:text-slate-200'
                }`}
              >{p}</button>
            ))}
          </div>
        </div>

        {/* Search */}
        <div className="relative mb-4">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
          <input
            className="input pl-9"
            placeholder="Search by name, domain, tech, skill…"
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
        </div>

        {/* Table */}
        <div className="flex-1 overflow-auto rounded-xl border border-border">
          <table className="w-full text-sm">
            <thead className="bg-bg-elevated sticky top-0 z-10">
              <tr>
                <th className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider w-6">#</th>
                <th className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Project</th>
                <th className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Domains</th>
                <SortTh label="Overall"     col="overall_score"              current={sortKey} dir={sortDir} onClick={handleSort} />
                <SortTh label="Resume"      col="resume_worthiness_score"    current={sortKey} dir={sortDir} onClick={handleSort} />
                <SortTh label="Complexity"  col="complexity_score"           current={sortKey} dir={sortDir} onClick={handleSort} />
                <SortTh label="Uniqueness"  col="portfolio_uniqueness_score" current={sortKey} dir={sortDir} onClick={handleSort} />
                <th className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Priority</th>
                <th className="px-3 py-2.5 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Level</th>
              </tr>
            </thead>
            <tbody>
              {isLoading ? (
                <tr><td colSpan={9} className="text-center py-16 text-slate-500">Loading…</td></tr>
              ) : filtered.map((repo, i) => (
                <tr
                  key={repo.project_name + i}
                  onClick={() => setSelected(selected?.project_name === repo.project_name ? null : repo)}
                  className={`border-t border-border cursor-pointer transition-colors ${
                    selected?.project_name === repo.project_name
                      ? 'bg-accent-cyan/5 border-l-2 border-l-accent-cyan'
                      : 'hover:bg-bg-elevated'
                  }`}
                >
                  <td className="px-3 py-2.5 text-xs text-slate-600 font-mono">{i + 1}</td>
                  <td className="px-3 py-2.5 max-w-[180px]">
                    <p className="font-medium text-slate-200 truncate">{repo.project_name}</p>
                  </td>
                  <td className="px-3 py-2.5">
                    <div className="flex flex-wrap gap-1">
                      {repo.domains.slice(0, 2).map(d => <DomainTag key={d} name={d} />)}
                    </div>
                  </td>
                  <td className="px-3 py-2.5 w-32">
                    <ScoreBar value={Math.round(repo.overall_score)} max={100} size="sm" />
                  </td>
                  <td className="px-3 py-2.5 w-28">
                    <ScoreBar value={repo.resume_worthiness_score} max={100} size="sm" />
                  </td>
                  <td className="px-3 py-2.5 w-24">
                    <ScoreBar value={repo.complexity_score} max={10} size="sm" />
                  </td>
                  <td className="px-3 py-2.5 w-28">
                    <ScoreBar value={repo.portfolio_uniqueness_score} max={100} size="sm" />
                  </td>
                  <td className="px-3 py-2.5"><PriorityBadge priority={repo.resume_priority} /></td>
                  <td className="px-3 py-2.5"><UniquenessBadge level={repo.uniqueness_level} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Detail panel */}
      {selected && (
        <div className="w-80 flex-shrink-0 border-l border-border overflow-y-auto p-5 space-y-4 animate-slide-up">
          <div className="flex items-start justify-between">
            <h3 className="text-sm font-bold text-slate-100 leading-tight">{selected.project_name}</h3>
            <button onClick={() => setSelected(null)} className="text-slate-500 hover:text-slate-200 text-lg leading-none">×</button>
          </div>

          <p className="text-xs text-slate-400 leading-relaxed">{selected.executive_summary}</p>

          <div className="space-y-2">
            <Row label="Priority"   value={<PriorityBadge priority={selected.resume_priority} />} />
            <Row label="Uniqueness" value={<UniquenessBadge level={selected.uniqueness_level} />} />
            <Row label="Resume"     value={<ScoreBar value={selected.resume_worthiness_score} max={100} size="sm" />} />
            <Row label="Complexity" value={<ScoreBar value={selected.complexity_score} max={10} size="sm" />} />
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Tech Stack</p>
            <div className="flex flex-wrap gap-1">
              {selected.tech_stack.map(t => <DomainTag key={t} name={t} />)}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Skills</p>
            <div className="flex flex-wrap gap-1">
              {selected.skills.slice(0, 12).map(s => <DomainTag key={s} name={s} />)}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Business Impact</p>
            <p className="text-xs text-slate-400 leading-relaxed">{selected.business_impact}</p>
          </div>

          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Top Role Scores</p>
            <div className="space-y-1.5">
              {Object.entries(selected.role_scores)
                .sort((a, b) => b[1] - a[1])
                .slice(0, 5)
                .map(([role, score]) => (
                  <div key={role} className="flex items-center gap-2">
                    <span className="text-xs text-slate-400 w-28 truncate">{role}</span>
                    <div className="flex-1"><ScoreBar value={score} max={10} size="sm" /></div>
                  </div>
                ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-2">
      <span className="text-xs text-slate-500">{label}</span>
      <div className="flex-1 max-w-[140px]">{value}</div>
    </div>
  )
}
