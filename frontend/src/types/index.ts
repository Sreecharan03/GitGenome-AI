export interface PortfolioSummary {
  total_projects: number
  high_priority_projects: number
  average_complexity: number
  average_resume_score: number
}

export interface RepositoryAnalysis {
  project_name: string
  executive_summary: string
  problem_statement: string
  domains: string[]
  technical_architecture: string
  tech_stack: string[]
  skills: string[]
  complexity_score: number
  complexity_reasoning: string
  business_impact: string
  resume_priority: 'High' | 'Medium' | 'Low'
  resume_worthiness_score: number
  should_appear_on_resume: boolean
  reasoning: string
  portfolio_uniqueness_score: number
  uniqueness_level: 'Common' | 'Moderately Unique' | 'Highly Unique' | 'Exceptional'
  role_scores: Record<string, number>
  overall_score: number
}

export interface RoleResult {
  role: string
  project_name: string
  score: number
}

export interface DomainCount {
  domain: string
  count: number
}

export interface SearchResult {
  repository_name: string
  score: number
  executive_summary: string
  domains: string[]
  skills: string[]
}

export interface JobStatus {
  job_id: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  total: number
  completed: number
  failed: number
  progress_pct: number
  step: string
  started_at: string | null
  completed_at: string | null
  error: string | null
}
