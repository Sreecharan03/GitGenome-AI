"""
GitGenome AI — Terminal Dashboard
Run: python3 dashboard.py
"""
import sys
import requests
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich.rule import Rule
from rich import box

BASE = "http://localhost:8000/api/v1"
console = Console()


def get(path: str) -> dict | list:
    try:
        r = requests.get(f"{BASE}{path}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        console.print(f"[red]API error ({path}): {e}[/red]")
        return {}


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def score_bar(score: float, max_val: float = 100, width: int = 20) -> str:
    filled = int((score / max_val) * width)
    bar = "█" * filled + "░" * (width - filled)
    return bar


def score_color(score: float, max_val: float = 100) -> str:
    pct = score / max_val
    if pct >= 0.75:
        return "bright_green"
    elif pct >= 0.5:
        return "yellow"
    elif pct >= 0.25:
        return "orange3"
    return "red"


def priority_badge(priority: str) -> Text:
    colors = {"High": "bright_green", "Medium": "yellow", "Low": "red"}
    return Text(f" {priority} ", style=f"bold {colors.get(priority, 'white')} on grey23")


def uniqueness_badge(level: str) -> Text:
    colors = {
        "Exceptional": "bright_magenta",
        "Highly Unique": "bright_cyan",
        "Moderately Unique": "yellow",
        "Common": "dim",
    }
    return Text(level, style=colors.get(level, "white"))


# ------------------------------------------------------------------
# Sections
# ------------------------------------------------------------------

def render_summary(summary: dict) -> Panel:
    total = summary.get("total_projects", 0)
    high = summary.get("high_priority_projects", 0)
    avg_c = summary.get("average_complexity", 0)
    avg_r = summary.get("average_resume_score", 0)

    cards = []
    for label, value, color in [
        ("Total Projects",       str(total),          "bright_cyan"),
        ("High Priority",        str(high),           "bright_green"),
        ("Avg Complexity",       f"{avg_c:.1f} / 10", "yellow"),
        ("Avg Resume Score",     f"{avg_r:.1f} / 100","bright_magenta"),
    ]:
        t = Text()
        t.append(f"\n  {value}\n", style=f"bold {color} font-size:24")
        t.append(f"  {label}\n", style="dim")
        cards.append(Panel(t, expand=True, border_style=color))

    return Panel(
        Columns(cards, equal=True, expand=True),
        title="[bold white]Portfolio Overview[/bold white]",
        border_style="bright_blue",
        padding=(0, 1),
    )


def render_ranked_table(analyses: list) -> Table:
    table = Table(
        title="Repository Rankings",
        box=box.ROUNDED,
        border_style="bright_blue",
        header_style="bold bright_white",
        show_lines=True,
        expand=True,
    )
    table.add_column("#",             style="dim",          width=3,  justify="right")
    table.add_column("Repository",    style="bold cyan",    min_width=28)
    table.add_column("Domains",       style="dim white",    min_width=22)
    table.add_column("Resume Score",  justify="center",     width=22)
    table.add_column("Complexity",    justify="center",     width=12)
    table.add_column("Uniqueness",    justify="left",       min_width=18)
    table.add_column("Priority",      justify="center",     width=10)
    table.add_column("Overall",       justify="center",     width=22)

    for i, a in enumerate(analyses, 1):
        rs  = a.get("resume_worthiness_score", 0)
        cs  = a.get("complexity_score", 0)
        ov  = a.get("overall_score", 0)
        domains = ", ".join(a.get("domains", [])[:2])

        table.add_row(
            str(i),
            a.get("project_name", ""),
            domains,
            Text(f"{rs:>3}  {score_bar(rs, 100, 12)}", style=score_color(rs, 100)),
            Text(f"{cs}/10", style=score_color(cs, 10)),
            uniqueness_badge(a.get("uniqueness_level", "")),
            priority_badge(a.get("resume_priority", "")),
            Text(f"{ov:5.1f}  {score_bar(ov, 100, 12)}", style=score_color(ov, 100)),
        )
    return table


def render_roles_table(role_results: list) -> Table:
    table = Table(
        title="Best Project Per Target Role",
        box=box.ROUNDED,
        border_style="bright_blue",
        header_style="bold bright_white",
        show_lines=True,
        expand=True,
    )
    table.add_column("Role",          style="bold yellow",  min_width=26)
    table.add_column("Best Project",  style="bold cyan",    min_width=32)
    table.add_column("Score",         justify="center",     width=20)

    for r in role_results:
        score = r.get("score", 0)
        table.add_row(
            r.get("role", ""),
            r.get("project_name", ""),
            Text(f"{score}/10  {score_bar(score, 10, 12)}", style=score_color(score, 10)),
        )
    return table


def render_domains(domains: list) -> Panel:
    if not domains:
        return Panel("[dim]No domain data[/dim]", title="Domain Distribution")

    max_count = max(d["count"] for d in domains)
    lines = Text()
    for d in domains:
        count = d["count"]
        bar = score_bar(count, max_count, 24)
        color = score_color(count, max_count)
        lines.append(f"  {d['domain']:<32}", style="white")
        lines.append(f"{bar} ", style=color)
        lines.append(f"{count}\n", style="bold white")

    return Panel(lines, title="[bold white]Domain Distribution[/bold white]", border_style="bright_blue", padding=(0, 1))


def render_top_skills(analyses: list) -> Panel:
    skill_counts: dict = {}
    for a in analyses:
        for skill in a.get("skills", []):
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

    top = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:20]
    if not top:
        return Panel("[dim]No skill data[/dim]", title="Top Skills")

    max_count = top[0][1]
    lines = Text()
    for skill, count in top:
        bar = score_bar(count, max_count, 18)
        color = score_color(count, max_count)
        lines.append(f"  {skill:<36}", style="white")
        lines.append(f"{bar} ", style=color)
        lines.append(f"{count}\n", style="bold white")

    return Panel(lines, title="[bold white]Top Skills Across Portfolio[/bold white]", border_style="bright_blue", padding=(0, 1))


def render_tech_stack(analyses: list) -> Panel:
    tech_counts: dict = {}
    for a in analyses:
        for tech in a.get("tech_stack", []):
            tech_counts[tech] = tech_counts.get(tech, 0) + 1

    top = sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)[:20]
    if not top:
        return Panel("[dim]No tech stack data[/dim]", title="Tech Stack")

    max_count = top[0][1]
    lines = Text()
    for tech, count in top:
        bar = score_bar(count, max_count, 18)
        color = score_color(count, max_count)
        lines.append(f"  {tech:<36}", style="white")
        lines.append(f"{bar} ", style=color)
        lines.append(f"{count}\n", style="bold white")

    return Panel(lines, title="[bold white]Tech Stack Distribution[/bold white]", border_style="bright_blue", padding=(0, 1))


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main():
    console.print()
    console.print(Rule("[bold bright_cyan]  GitGenome AI — Portfolio Intelligence Dashboard  [/bold bright_cyan]"))
    console.print()

    # Fetch all data
    with console.status("[bold cyan]Fetching portfolio data...[/bold cyan]"):
        summary   = get("/portfolio/summary")
        analyses  = get("/analysis?limit=100")
        roles_raw = get("/portfolio/roles")
        domains   = get("/portfolio/domains")

    if not analyses:
        console.print("[red]No analyses found. Run a batch job first:[/red]")
        console.print("  curl -X POST http://localhost:8000/api/v1/jobs/start -H 'Content-Type: application/json' -d '{}'")
        sys.exit(1)

    role_results = roles_raw.get("results", []) if isinstance(roles_raw, dict) else []
    domain_list  = domains.get("domains", []) if isinstance(domains, dict) else []

    # Render
    console.print(render_summary(summary))
    console.print()

    console.print(render_ranked_table(analyses if isinstance(analyses, list) else []))
    console.print()

    console.print(Columns([
        render_domains(domain_list),
        render_top_skills(analyses if isinstance(analyses, list) else []),
    ], equal=True, expand=True))
    console.print()

    console.print(render_tech_stack(analyses if isinstance(analyses, list) else []))
    console.print()

    console.print(render_roles_table(role_results))
    console.print()

    console.print(Rule("[dim]API: http://localhost:8000/docs[/dim]"))
    console.print()


if __name__ == "__main__":
    main()
