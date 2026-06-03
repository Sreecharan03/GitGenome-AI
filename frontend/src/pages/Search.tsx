import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { Search as SearchIcon, Loader2, Sparkles } from 'lucide-react'
import { searchApi } from '../api/client'
import { DomainTag } from '../components/Badge'
import ScoreBar from '../components/ScoreBar'

const SUGGESTIONS = [
  'computer vision object detection',
  'generative AI language model',
  'RAG pipeline with LangChain',
  'real-time data processing',
  'healthcare machine learning',
  'agentic AI multi-agent system',
]

export default function Search() {
  const [query, setQuery] = useState('')
  const [topK, setTopK] = useState(10)

  const { mutate, data, isPending, isError } = useMutation({
    mutationFn: () => searchApi.search(query, topK),
  })

  const handleSearch = (q?: string) => {
    const text = q ?? query
    if (!text.trim()) return
    if (q) setQuery(q)
    mutate()
  }

  return (
    <div className="p-6 space-y-6 animate-fade-in max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">Semantic Search</h1>
        <p className="text-sm text-slate-500 mt-1">Find repositories by concept, not just keywords. Powered by FAISS + BGE embeddings.</p>
      </div>

      {/* Search bar */}
      <div className="card space-y-4">
        <div className="flex gap-3">
          <div className="relative flex-1">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
            <input
              className="input pl-9"
              placeholder="e.g. deep learning for medical image analysis"
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleSearch()}
            />
          </div>
          <select
            value={topK}
            onChange={e => setTopK(Number(e.target.value))}
            className="input w-24"
          >
            {[5, 10, 15, 20].map(n => <option key={n} value={n}>Top {n}</option>)}
          </select>
          <button className="btn-primary flex items-center gap-2 px-5" onClick={() => handleSearch()}>
            {isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
            Search
          </button>
        </div>

        {/* Suggestions */}
        <div>
          <p className="text-xs text-slate-500 mb-2">Try:</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map(s => (
              <button
                key={s}
                onClick={() => handleSearch(s)}
                className="px-3 py-1.5 rounded-lg text-xs border border-border text-slate-400 hover:border-accent-cyan/40 hover:text-accent-cyan transition-all"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Results */}
      {isError && (
        <div className="card border-red-500/20 bg-red-500/5">
          <p className="text-sm text-red-400">Search failed. Make sure the API server is running and a batch analysis has been completed.</p>
        </div>
      )}

      {data && (
        <div className="space-y-3">
          <p className="text-xs text-slate-500">{data.total_results} results for <span className="text-slate-300 font-medium">"{data.query}"</span></p>
          {data.results.map((r, i) => (
            <div key={r.repository_name + i} className="card hover:border-border-bright transition-all group animate-slide-up" style={{ animationDelay: `${i * 50}ms` }}>
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs text-slate-600 font-mono w-4">{i + 1}</span>
                    <h3 className="text-sm font-semibold text-slate-200">{r.repository_name}</h3>
                  </div>
                  <p className="text-xs text-slate-400 leading-relaxed ml-6">{r.executive_summary}</p>
                  <div className="flex flex-wrap gap-1 mt-2 ml-6">
                    {r.domains.map(d => <DomainTag key={d} name={d} />)}
                    {r.skills.slice(0, 4).map(s => <DomainTag key={s} name={s} />)}
                  </div>
                </div>
                <div className="flex-shrink-0 w-32 text-right">
                  <p className="text-xs text-slate-500 mb-1">Similarity</p>
                  <p className="text-lg font-bold font-mono text-accent-cyan">{(r.score * 100).toFixed(1)}<span className="text-xs text-slate-500">%</span></p>
                  <div className="mt-1">
                    <ScoreBar value={r.score * 100} max={100} size="sm" showLabel={false} />
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {!data && !isPending && (
        <div className="flex flex-col items-center justify-center py-16 text-slate-600 space-y-3">
          <SearchIcon className="w-12 h-12 opacity-20" />
          <p className="text-sm">Enter a query to search your portfolio</p>
        </div>
      )}
    </div>
  )
}
