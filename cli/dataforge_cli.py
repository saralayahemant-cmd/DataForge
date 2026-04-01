"""DataForge CLI Tool - Standalone command-line interface for dataset quality analysis."""

import json
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress
from rich.box import ROUNDED

console = Console()


class QualityScoreFormatter:
    """Format quality scores with letter grades and visual indicators."""

    @staticmethod
    def get_grade(score: float) -> str:
        """Convert numeric score (0-100) to letter grade."""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"

    @staticmethod
    def get_color(score: float) -> str:
        """Get color for score display."""
        if score >= 90:
            return "green"
        elif score >= 80:
            return "cyan"
        elif score >= 70:
            return "yellow"
        elif score >= 60:
            return "orange3"
        else:
            return "red"

    @staticmethod
    def format_score(score: float) -> str:
        """Format score with color and grade."""
        grade = QualityScoreFormatter.get_grade(score)
        color = QualityScoreFormatter.get_color(score)
        return f"[{color}]{score:.0f}/100  [{grade}][/{color}]"


def format_report_header(report: dict) -> Panel:
    """Create formatted report header panel."""
    overall_score = report.get("overall_score", 0)
    metrics = report.get("metrics", {})

    table = Table(title="Quality Metrics", box=ROUNDED, show_header=False)
    table.add_column("Metric", style="cyan")
    table.add_column("Score", justify="right", style="bold")

    metrics_order = ["completeness", "uniqueness", "consistency", "validity"]
    for metric in metrics_order:
        if metric in metrics:
            score = metrics[metric].get("score", 0)
            table.add_row(metric.capitalize(), QualityScoreFormatter.format_score(score))

    return Panel(
        table,
        title=f"Overall: {QualityScoreFormatter.format_score(overall_score)}",
        border_style="blue",
    )


def format_issues(report: dict) -> None:
    """Display quality issues with recommendations."""
    issues = report.get("issues", [])

    if not issues:
        console.print("[green]✓ No quality issues detected![/green]")
        return

    # Categorize issues
    critical = [i for i in issues if i.get("severity") == "critical"]
    warnings = [i for i in issues if i.get("severity") == "warning"]
    info = [i for i in issues if i.get("severity") == "info"]

    console.print(f"\n[bold]Issues Summary:[/bold]")
    console.print(f"  [red]CRITICAL ({len(critical)})[/red]  "
                  f"[yellow]WARNING ({len(warnings)})[/yellow]  "
                  f"[blue]INFO ({len(info)})[/blue]\n")

    for issue in critical + warnings + info:
        severity = issue.get("severity", "info").upper()
        column_name = issue.get("column", "N/A")
        description = issue.get("description", "")
        recommendation = issue.get("recommendation", "")

        color_map = {"CRITICAL": "red", "WARNING": "yellow", "INFO": "blue"}
        color = color_map.get(severity, "white")

        console.print(f"[{color}][{severity}][/{color}] {column_name}: {description}")
        if recommendation:
            console.print(f"  → {recommendation}")


@click.group()
@click.version_option("1.0.0", prog_name="DataForge")
def cli():
    """DataForge - Enterprise Dataset Quality Analysis Tool."""
    pass


@cli.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option(
    "--target-col",
    help="Target/label column name",
    default=None,
)
@click.option(
    "--sensitive-cols",
    help="Comma-separated sensitive columns for bias detection",
    default=None,
)
@click.option(
    "--output",
    type=click.Choice(["text", "json", "html"]),
    default="text",
    help="Output format",
)
@click.option(
    "--save",
    type=click.Path(),
    help="Save report to file",
    default=None,
)
@click.option(
    "--threshold",
    type=float,
    default=0.7,
    help="Bias detection threshold (0.0-1.0)",
)
def analyze(
    file_path: str,
    target_col: Optional[str],
    sensitive_cols: Optional[str],
    output: str,
    save: Optional[str],
    threshold: float,
):
    """Analyze dataset quality with AI insights.

    \b
    FILE_PATH: Path to CSV file to analyze

    \b
    Examples:
      dataforge analyze data.csv
      dataforge analyze data.csv --target-col score --output json
      dataforge analyze data.csv --sensitive-cols gender,age --threshold 0.8
    """
    console.print(f"[cyan]Analyzing: {file_path}[/cyan]")

    file_path = Path(file_path)
    if not file_path.exists():
        console.print(f"[red]Error: File not found: {file_path}[/red]")
        sys.exit(1)

    try:
        # Import analytics locally (allows running without package installed)
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from dataforge_analytics.analyzer import DataQualityAnalyzer

        analyzer = DataQualityAnalyzer()

        with Progress() as progress:
            task = progress.add_task("[cyan]Analyzing...", total=100)

            # Run analysis
            report = analyzer.analyze_dataset(
                str(file_path),
                target_column=target_col,
                sensitive_columns=sensitive_cols.split(",")
                if sensitive_cols
                else None,
                bias_threshold=threshold,
            )
            progress.update(task, completed=100)

        # Format and display output
        if output == "text":
            console.print("\n")
            console.print(format_report_header(report))
            console.print("\n")
            format_issues(report)
            console.print("\n")

        elif output == "json":
            console.print(json.dumps(report, indent=2))

        elif output == "html":
            # Generate simple HTML report
            from dataforge_analytics.reporters import HTMLReporter
            html_reporter = HTMLReporter()
            html_content = html_reporter.generate(report)
            save_path = save or "report.html"
            Path(save_path).write_text(html_content)
            console.print(f"[green]HTML report saved to: {save_path}[/green]")
            return

        # Save report if path provided
        if save:
            Path(save).parent.mkdir(parents=True, exist_ok=True)
            if output == "json":
                Path(save).write_text(json.dumps(report, indent=2))
            else:
                # Text format - save formatted output
                Path(save).write_text(json.dumps(report, indent=2))
            console.print(f"\n[green]Report saved to: {save}[/green]")

    except ImportError:
        console.print(
            "[red]Error: dataforge_analytics not found. "
            "Make sure you're in the DataForge project directory.[/red]"
        )
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Analysis failed: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("file_path", type=click.Path(exists=True))
def profile(file_path: str):
    """Generate quick dataset profile (no AI/API required).

    \b
    FILE_PATH: Path to CSV file

    \b
    Examples:
      dataforge profile data.csv
    """
    console.print(f"[cyan]Profiling: {file_path}[/cyan]")

    try:
        import pandas as pd
        
        df = pd.read_csv(file_path)
        
        # Display dataset info
        table = Table(title="Dataset Profile", box=ROUNDED)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Rows", f"{len(df):,}")
        table.add_row("Columns", f"{len(df.columns)}")
        table.add_row("Memory", f"{df.memory_usage(deep=True).sum() / 1e6:.2f} MB")
        table.add_row("Duplicate Rows", f"{df.duplicated().sum():,}")
        table.add_row("Missing Values", f"{df.isna().sum().sum():,}")
        
        console.print(table)
        
        # Column detail
        console.print("\n[bold]Columns:[/bold]")
        col_table = Table(box=ROUNDED)
        col_table.add_column("Column", style="cyan")
        col_table.add_column("Type", style="magenta")
        col_table.add_column("Non-Null", style="green")
        col_table.add_column("Unique", style="yellow")
        
        for col in df.columns:
            col_table.add_row(
                col,
                str(df[col].dtype),
                f"{df[col].notna().sum()}/{len(df)}",
                f"{df[col].nunique()}",
            )
        
        console.print(col_table)
        
    except Exception as e:
        console.print(f"[red]Profile failed: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("file1", type=click.Path(exists=True))
@click.argument("file2", type=click.Path(exists=True))
def compare(file1: str, file2: str):
    """Compare quality scores of two datasets.

    \b
    FILE1: First CSV file
    FILE2: Second CSV file

    \b
    Examples:
      dataforge compare data_v1.csv data_v2.csv
    """
    console.print(f"[cyan]Comparing: {file1} vs {file2}[/cyan]")
    console.print("[yellow]Note: Running this requires the full analytical pipeline.[/yellow]")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from dataforge_analytics.comparator import DatasetComparator
        
        comparator = DatasetComparator()
        comparison = comparator.compare(file1, file2)
        
        # Display comparison table
        table = Table(title="Dataset Comparison", box=ROUNDED)
        table.add_column("Metric", style="cyan")
        table.add_column(Path(file1).name, style="magenta")
        table.add_column(Path(file2).name, style="green")
        table.add_column("Δ", style="yellow")
        
        for metric, values in comparison.items():
            if isinstance(values, dict):
                file1_val = values.get("file1", "N/A")
                file2_val = values.get("file2", "N/A")
                delta = values.get("delta", "N/A")
                table.add_row(metric.capitalize(), str(file1_val), str(file2_val), str(delta))
        
        console.print(table)
        
    except Exception as e:
        console.print(f"[red]Comparison failed: {str(e)}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    cli()
