import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Play, RefreshCw, CheckCircle2, XCircle, Clock, Loader2, Zap } from 'lucide-react'
import { jobsApi } from '../api/client'
import { useUser } from '../context/UserContext'
import type { JobStatus } from '../types'

function StatusIcon({ status }: { status: JobStatus['status'] }) {
  if (status === 'completed') return <CheckCircle2 className="w-4 h-4 text-emerald-400" />
  if (status === 'failed')    return <XCircle className="w-4 h-4 text-red-400" />
  if (status === 'running')   return <Loader2 className="w-4 h-4 text-accent-cyan animate-spin" />
  return <Clock className="w-4 h-4 text-slate-500" />
}

function ProgressBar({ pct }: { pct: number }) {
  return (
    <div className="h-1.5 bg-bg-elevated rounded-full overflow-hidden">
      <div
        className="h-full bg-gradient-to-r from-accent-cyan to-accent-purple rounded-full transition-all duration-500"
        style={{ width: `${pct}%` }}
      />
    </div>
  )
}

function JobCard({ job }: { job: JobStatus }) {
  const { data: live } = useQuery({
    queryKey: ['job', job.job_id],
    queryFn: () => jobsApi.getStatus(job.job_id),
    refetchInterval: job.status === 'running' || job.status === 'pending' ? 5000 : false,
    initialData: job,
  })

  const j = live ?? job
  const started = j.started_at ? new Date(j.started_at).toLocaleString() : '—'
  const ended = j.completed_at ? new Date(j.completed_at).toLocaleString() : '—'
  const duration = j.started_at && j.completed_at
    ? Math.round((new Date(j.completed_at).getTime() - new Date(j.started_at).getTime()) / 1000)
    : null

  return (
    <div className="card space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <StatusIcon status={j.status} />
          <span className="text-xs font-mono text-slate-400">{j.job_id.slice(0, 8)}…</span>
          <span className={`text-xs font-semibold uppercase ${
            j.status === 'completed' ? 'text-emerald-400' :
            j.status === 'failed'    ? 'text-red-400' :
            j.status === 'running'   ? 'text-accent-cyan' : 'text-slate-500'
          }`}>{j.status}</span>
        </div>
        <span className="text-xs text-slate-500">{j.progress_pct.toFixed(1)}%</span>
      </div>

      <ProgressBar pct={j.progress_pct} />

      <div className="grid grid-cols-3 gap-3 text-xs">
        <div><p className="text-slate-500">Total</p><p className="font-mono font-semibold text-slate-200">{j.total}</p></div>
        <div><p className="text-slate-500">Done</p><p className="font-mono font-semibold text-emerald-400">{j.completed}</p></div>
        <div><p className="text-slate-500">Failed</p><p className="font-mono font-semibold text-red-400">{j.failed}</p></div>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs border-t border-border pt-3">
        <div><p className="text-slate-500">Started</p><p className="text-slate-400">{started}</p></div>
        <div>
          <p className="text-slate-500">{j.completed_at ? 'Completed' : 'Running'}</p>
          <p className="text-slate-400">{j.completed_at ? ended : '…'}</p>
        </div>
      </div>

      {duration !== null && (
        <p className="text-xs text-slate-500">Duration: <span className="text-slate-300 font-mono">{duration}s</span></p>
      )}
      {j.error && <p className="text-xs text-red-400 bg-red-500/10 rounded px-2 py-1">{j.error}</p>}
    </div>
  )
}

export default function Jobs() {
  const { currentUser } = useUser()
  const [force, setForce] = useState(false)
  const qc = useQueryClient()

  const { data: jobs = [], isLoading, refetch } = useQuery({
    queryKey: ['jobs'],
    queryFn: jobsApi.getAll,
    refetchInterval: 10000,
  })

  const { mutate: startJob, isPending } = useMutation({
    mutationFn: () => jobsApi.start(force, currentUser),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['jobs'] }); refetch() },
  })

  const running = jobs.filter(j => j.status === 'running' || j.status === 'pending')
  const hasRunning = running.length > 0

  return (
    <div className="p-6 space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Analysis Jobs</h1>
        <p className="text-sm text-slate-500 mt-1">Trigger and monitor batch analysis runs</p>
      </div>

      {/* Trigger card */}
      <div className="card border-border-bright glow-cyan space-y-4">
        <div className="flex items-center gap-2">
          <Zap className="w-4 h-4 text-accent-cyan" />
          <h2 className="text-sm font-semibold text-slate-200">New Analysis Job</h2>
        </div>
        <p className="text-xs text-slate-400">Analyzes all repositories in <code className="font-mono bg-bg-elevated px-1 py-0.5 rounded text-accent-cyan">data/repos/{currentUser || '<username>'}/</code> using the LLM pipeline.</p>

        <div className="flex items-center gap-3">
          <label className="flex items-center gap-2 cursor-pointer">
            <div
              onClick={() => setForce(f => !f)}
              className={`w-9 h-5 rounded-full transition-colors relative cursor-pointer ${force ? 'bg-accent-cyan' : 'bg-bg-elevated border border-border'}`}
            >
              <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-transform ${force ? 'left-4' : 'left-0.5'}`} />
            </div>
            <span className="text-xs text-slate-400">Force re-analyze (skip cache)</span>
          </label>
        </div>

        <button
          className="btn-primary flex items-center gap-2"
          onClick={() => startJob()}
          disabled={isPending || hasRunning}
        >
          {isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
          {hasRunning ? 'Job already running…' : 'Start Analysis'}
        </button>
      </div>

      {/* Job history */}
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-slate-300">Job History</h2>
        <button onClick={() => refetch()} className="btn-ghost flex items-center gap-1.5 py-1.5">
          <RefreshCw className="w-3.5 h-3.5" /> Refresh
        </button>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="card h-40 animate-pulse bg-bg-elevated" />
          ))}
        </div>
      ) : jobs.length === 0 ? (
        <div className="card text-center py-12">
          <Zap className="w-8 h-8 text-slate-700 mx-auto mb-2" />
          <p className="text-sm text-slate-500">No jobs yet. Start your first analysis above.</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-4">
          {jobs.map(j => <JobCard key={j.job_id} job={j} />)}
        </div>
      )}
    </div>
  )
}
