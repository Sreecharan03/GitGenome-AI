import { useState, useEffect, useRef } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import {
  LayoutDashboard, FolderGit2, Users, Search, Zap, Github,
  ChevronDown, Plus, Check, UserCircle2, X, KeyRound,
  Loader2, CheckCircle2, XCircle,
} from 'lucide-react'
import clsx from 'clsx'
import { useUser } from '../context/UserContext'
import { profilesApi, jobsApi } from '../api/client'
import type { JobStatus } from '../types'

const nav = [
  { to: '/',             icon: LayoutDashboard, label: 'Dashboard'    },
  { to: '/repositories', icon: FolderGit2,      label: 'Repositories' },
  { to: '/roles',        icon: Users,           label: 'Role Fit'     },
  { to: '/search',       icon: Search,          label: 'Search'       },
  { to: '/jobs',         icon: Zap,             label: 'Jobs'         },
]

type ModalPhase = 'form' | 'running' | 'done' | 'error'

function AddProfileModal({ onClose, onAdded }: { onClose: () => void; onAdded: (u: string) => void }) {
  const [username, setUsername] = useState('')
  const [token, setToken] = useState('')
  const [showToken, setShowToken] = useState(false)
  const [phase, setPhase] = useState<ModalPhase>('form')
  const [job, setJob] = useState<JobStatus | null>(null)
  const [errorMsg, setErrorMsg] = useState('')
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const stopPolling = () => {
    if (pollRef.current) { clearInterval(pollRef.current); pollRef.current = null }
  }

  useEffect(() => () => stopPolling(), [])

  const handleStart = async () => {
    if (!username.trim()) return
    setPhase('running')
    setErrorMsg('')
    try {
      const started = await profilesApi.setup(username.trim(), token.trim())
      setJob(started)
      onAdded(username.trim())

      // Poll every 3 s for live step updates
      pollRef.current = setInterval(async () => {
        try {
          const updated = await jobsApi.getStatus(started.job_id)
          setJob(updated)
          if (updated.status === 'completed') {
            stopPolling(); setPhase('done')
          } else if (updated.status === 'failed') {
            stopPolling(); setPhase('error')
            setErrorMsg(updated.error ?? 'Job failed.')
          }
        } catch { stopPolling(); setPhase('error'); setErrorMsg('Lost connection to server.') }
      }, 3000)
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } } }
      setPhase('error')
      setErrorMsg(err?.response?.data?.detail ?? 'Failed to start. Is the server running?')
    }
  }

  const pct = job ? (job.total > 0 ? Math.round((job.completed + job.failed) / job.total * 100) : 0) : 0

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm">
      <div className="w-[420px] bg-bg-card border border-border rounded-2xl p-6 shadow-2xl animate-slide-up">

        {/* Header */}
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-sm font-bold text-slate-100">Add GitHub Profile</h2>
          <button onClick={onClose} className="text-slate-500 hover:text-slate-200 transition-colors">
            <X className="w-4 h-4" />
          </button>
        </div>

        {phase === 'form' && (
          <>
            <p className="text-xs text-slate-500 mb-4 leading-relaxed">
              Enter a GitHub username to automatically fetch repos, clone them, and run AI analysis — no terminal commands needed.
            </p>

            {/* Username */}
            <input
              className="input w-full mb-3"
              placeholder="GitHub username (e.g. torvalds)"
              value={username}
              onChange={e => setUsername(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleStart()}
              autoFocus
            />

            {/* Token toggle */}
            <button
              onClick={() => setShowToken(t => !t)}
              className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-300 transition-colors mb-2"
            >
              <KeyRound className="w-3 h-3" />
              {showToken ? 'Hide' : 'Add GitHub token'} (for private repos)
            </button>
            {showToken && (
              <input
                className="input w-full mb-3"
                type="password"
                placeholder="ghp_xxxxxxxxxxxxxxxxxxxx"
                value={token}
                onChange={e => setToken(e.target.value)}
              />
            )}

            <div className="flex gap-2 mt-4">
              <button
                onClick={handleStart}
                disabled={!username.trim()}
                className="flex-1 py-2 rounded-lg text-xs font-semibold bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30 hover:bg-accent-cyan/25 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
              >
                Analyze Profile
              </button>
              <button
                onClick={onClose}
                className="px-4 py-2 rounded-lg text-xs text-slate-400 border border-border hover:border-border-bright hover:text-slate-200 transition-all"
              >
                Cancel
              </button>
            </div>
          </>
        )}

        {phase === 'running' && (
          <div className="space-y-4">
            {/* Animated step */}
            <div className="flex items-center gap-3 p-3 bg-bg-elevated rounded-lg">
              <Loader2 className="w-4 h-4 text-accent-cyan animate-spin flex-shrink-0" />
              <p className="text-xs text-slate-300 leading-relaxed">{job?.step || 'Starting…'}</p>
            </div>

            {/* Progress bar — only once analysis starts (total > 0) */}
            {job && job.total > 0 && (
              <div className="space-y-1.5">
                <div className="flex justify-between text-xs text-slate-500">
                  <span>{job.completed + job.failed} / {job.total}</span>
                  <span>{pct}%</span>
                </div>
                <div className="h-1.5 bg-bg-elevated rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-accent-cyan to-accent-purple rounded-full transition-all duration-500"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </div>
            )}

            <p className="text-[11px] text-slate-600 text-center">
              This can take 20–40 min for a large portfolio. You can close this modal — the job runs in the background.
            </p>
            <button
              onClick={onClose}
              className="w-full py-2 rounded-lg text-xs text-slate-400 border border-border hover:border-border-bright hover:text-slate-200 transition-all"
            >
              Close & run in background
            </button>
          </div>
        )}

        {phase === 'done' && (
          <div className="space-y-4 text-center">
            <CheckCircle2 className="w-10 h-10 text-emerald-400 mx-auto" />
            <div>
              <p className="text-sm font-semibold text-slate-100">Profile Ready!</p>
              <p className="text-xs text-slate-400 mt-1">
                {job?.completed ?? 0} repositories analyzed for <span className="text-accent-cyan font-mono">{username}</span>
              </p>
            </div>
            <button
              onClick={onClose}
              className="w-full py-2 rounded-lg text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/25 transition-all"
            >
              View Profile
            </button>
          </div>
        )}

        {phase === 'error' && (
          <div className="space-y-4">
            <div className="flex items-start gap-2 p-3 bg-red-500/10 rounded-lg border border-red-500/20">
              <XCircle className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />
              <p className="text-xs text-red-300 leading-relaxed">{errorMsg}</p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => { setPhase('form'); setErrorMsg('') }}
                className="flex-1 py-2 rounded-lg text-xs font-semibold bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30 hover:bg-accent-cyan/25 transition-all"
              >
                Try Again
              </button>
              <button
                onClick={onClose}
                className="px-4 py-2 rounded-lg text-xs text-slate-400 border border-border hover:border-border-bright hover:text-slate-200 transition-all"
              >
                Close
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default function Layout() {
  const { currentUser, setCurrentUser, users } = useUser()
  const [dropdownOpen, setDropdownOpen] = useState(false)
  const [addModalOpen, setAddModalOpen] = useState(false)

  const handleUserSelect = (u: string) => {
    setCurrentUser(u)
    setDropdownOpen(false)
  }

  const handleProfileAdded = (u: string) => {
    setCurrentUser(u)
  }

  return (
    <div className="flex h-screen overflow-hidden bg-bg-base">

      {addModalOpen && (
        <AddProfileModal
          onClose={() => setAddModalOpen(false)}
          onAdded={u => { handleProfileAdded(u); setAddModalOpen(false) }}
        />
      )}

      {/* Sidebar */}
      <aside className="w-56 flex-shrink-0 flex flex-col bg-bg-card border-r border-border">
        {/* Logo */}
        <div className="px-5 py-5 border-b border-border">
          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-accent-cyan to-accent-purple flex items-center justify-center">
              <Github className="w-4 h-4 text-white" />
            </div>
            <div>
              <p className="text-sm font-bold text-slate-100 leading-none">GitGenome</p>
              <p className="text-[10px] text-accent-cyan font-mono mt-0.5">AI Platform</p>
            </div>
          </div>
        </div>

        {/* Profile Switcher */}
        <div className="px-3 pt-3 pb-1 border-b border-border">
          <p className="text-[10px] font-semibold text-slate-600 uppercase tracking-wider px-1 mb-1.5">Profile</p>
          <div className="relative">
            <button
              onClick={() => setDropdownOpen(o => !o)}
              className="w-full flex items-center gap-2 px-2.5 py-2 rounded-lg bg-bg-elevated border border-border hover:border-border-bright transition-all group"
            >
              <UserCircle2 className="w-4 h-4 text-accent-cyan flex-shrink-0" />
              <span className="flex-1 text-left text-xs font-medium text-slate-200 truncate">
                {currentUser || 'Select profile…'}
              </span>
              <ChevronDown className={clsx('w-3 h-3 text-slate-500 transition-transform', dropdownOpen && 'rotate-180')} />
            </button>

            {dropdownOpen && (
              <div className="absolute top-full mt-1 left-0 right-0 z-30 bg-bg-card border border-border rounded-lg shadow-xl overflow-hidden">
                {users.map(u => (
                  <button
                    key={u}
                    onClick={() => handleUserSelect(u)}
                    className="w-full flex items-center gap-2 px-3 py-2 text-xs hover:bg-bg-elevated transition-colors text-slate-300"
                  >
                    <UserCircle2 className="w-3.5 h-3.5 text-slate-500 flex-shrink-0" />
                    <span className="flex-1 text-left truncate">{u}</span>
                    {u === currentUser && <Check className="w-3 h-3 text-accent-cyan" />}
                  </button>
                ))}
                <button
                  onClick={() => { setDropdownOpen(false); setAddModalOpen(true) }}
                  className="w-full flex items-center gap-2 px-3 py-2 text-xs text-accent-cyan hover:bg-accent-cyan/5 transition-colors border-t border-border"
                >
                  <Plus className="w-3.5 h-3.5" />
                  Add profile…
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-3 space-y-1" onClick={() => setDropdownOpen(false)}>
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => clsx(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-150',
                isActive
                  ? 'bg-accent-cyan/10 text-accent-cyan border border-accent-cyan/20'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-bg-elevated'
              )}
            >
              <Icon className="w-4 h-4 flex-shrink-0" />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="px-5 py-4 border-t border-border">
          <p className="text-[10px] text-slate-600 font-mono">v1.0.0 · Qwen 2.5 32B</p>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto" onClick={() => setDropdownOpen(false)}>
        <Outlet />
      </main>
    </div>
  )
}
