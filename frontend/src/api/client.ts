import axios from 'axios'
import type {
  PortfolioSummary, RepositoryAnalysis, RoleResult,
  DomainCount, SearchResult, JobStatus,
} from '../types'

const api = axios.create({ baseURL: '/api/v1', timeout: 30000 })

function uq(username: string) {
  return username ? `?username=${encodeURIComponent(username)}` : ''
}

export const portfolioApi = {
  getSummary: (username = '') =>
    api.get<PortfolioSummary>(`/portfolio/summary${uq(username)}`).then(r => r.data),
  getTopProjects: (n = 100, username = '') =>
    api.get<{ projects: RepositoryAnalysis[] }>(`/portfolio/top-projects?n=${n}${username ? `&username=${encodeURIComponent(username)}` : ''}`).then(r => r.data.projects),
  getRoles: (username = '') =>
    api.get<{ results: RoleResult[] }>(`/portfolio/roles${uq(username)}`).then(r => r.data.results),
  getDomains: (username = '') =>
    api.get<{ domains: DomainCount[] }>(`/portfolio/domains${uq(username)}`).then(r => r.data.domains),
  getResumeProjects: (n = 6, username = '') =>
    api.get<{ projects: RepositoryAnalysis[] }>(`/portfolio/resume?top_n=${n}${username ? `&username=${encodeURIComponent(username)}` : ''}`).then(r => r.data.projects),
}

export const analysisApi = {
  getAll: (limit = 100, username = '') =>
    api.get<RepositoryAnalysis[]>(`/analysis?limit=${limit}${username ? `&username=${encodeURIComponent(username)}` : ''}`).then(r => r.data),
  getOne: (name: string) =>
    api.get<RepositoryAnalysis>(`/analysis/${encodeURIComponent(name)}`).then(r => r.data),
}

export const searchApi = {
  search: (query: string, top_k = 10) =>
    api.post<{ query: string; total_results: number; results: SearchResult[] }>(
      '/search', { query, top_k }
    ).then(r => r.data),
}

export const jobsApi = {
  start: (force = false, username = '') =>
    api.post<JobStatus>('/jobs/start', { force_reanalyze: force, github_username: username }).then(r => r.data),
  getStatus: (jobId: string) =>
    api.get<JobStatus>(`/jobs/${jobId}`).then(r => r.data),
  getAll: () =>
    api.get<JobStatus[]>('/jobs').then(r => r.data),
}

export const usersApi = {
  getAll: () =>
    api.get<{ users: string[] }>('/users').then(r => r.data.users),
}

export const profilesApi = {
  setup: (github_username: string, github_token = '', force_reanalyze = false) =>
    api.post<JobStatus>('/profiles/setup', { github_username, github_token, force_reanalyze }).then(r => r.data),
}
