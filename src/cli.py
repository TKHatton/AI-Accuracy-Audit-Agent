"""
Main CLI Interface for AI Accuracy Audit System
Entry point for all audit operations
"""

import click
import asyncio
import logging
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from datetime import datetime

from src.ui.terminal_ui import AuditConfigCollector
from src.core.auditor import AuditEngine, run_quick_test
from src.reports.report_generator import ReportGenerator
from src.core.models import AISystemType, AuditConfiguration
from src.config.settings import LOG_LEVEL, LOG_FORMAT, get_company_output_dir

console = Console()


def setup_logging(company_name: str = None, audit_date: datetime = None):
    """Configure logging - can be company-specific or general"""
    if company_name and audit_date:
        # Company-specific logging
        output_dir = get_company_output_dir(company_name, audit_date)
        log_file = output_dir / "audit_log.log"
    else:
        # General logging (for non-audit commands)
        from src.config.settings import OUTPUT_DIR
        logs_dir = OUTPUT_DIR / "_system_logs"
        logs_dir.mkdir(exist_ok=True)
        log_file = logs_dir / f"system_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    AI Accuracy Audit System

    Professional quarterly audits for businesses to understand how AI systems
    represent their brand and identify accuracy gaps.
    """
    setup_logging()


@cli.command()
def new():
    """Start a new audit (interactive mode)"""
    try:
        # Collect configuration
        collector = AuditConfigCollector()
        config = collector.create_audit_configuration()

        # Reconfigure logging for this specific company/date
        setup_logging(
            company_name=config.company_profile.company_name,
            audit_date=config.audit_date
        )

        # Run audit
        console.print("\n[bold cyan]Running Audit...[/bold cyan]\n")
        engine = AuditEngine()

        # Run async audit
        report = asyncio.run(engine.run_audit(config))

        # Generate report
        console.print("\n[yellow]Generating report...[/yellow]")
        generator = ReportGenerator()
        report_path = generator.generate_report(report)

        # Show output location
        output_dir = get_company_output_dir(
            config.company_profile.company_name,
            config.audit_date
        )

        console.print(f"\n[bold green]✓ Audit Complete![/bold green]")
        console.print(f"\n[cyan]Output Directory:[/cyan] {output_dir}")
        console.print(f"[cyan]  - Report:[/cyan] AI_Accuracy_Audit_Report.docx")
        console.print(f"[cyan]  - Log:[/cyan] audit_log.log")
        console.print(f"\n[cyan]Audit ID:[/cyan] {report.audit_id}")
        console.print(f"[cyan]Overall Score:[/cyan] {report.overall_score:.1f}%\n")

    except KeyboardInterrupt:
        console.print("\n[yellow]Audit cancelled by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Error: {str(e)}[/red]")
        logging.error(f"Audit failed: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
@click.option('--client', required=True, help='Client company name')
def run(client: str):
    """Run audit for an existing client using saved configuration"""
    console.print(f"[yellow]Feature coming soon: Run audit for {client}[/yellow]")
    console.print("Use 'ai-audit new' to create a new audit")


@cli.command()
@click.option('--client', help='Filter by client name')
def history(client: str):
    """View audit history"""
    try:
        engine = AuditEngine()

        if client:
            audits = engine.get_client_history(client)
            console.print(f"\n[bold cyan]Audit History for {client}[/bold cyan]\n")
        else:
            audits = []
            for client_data in engine.list_all_clients():
                client_audits = engine.get_client_history(client_data['company_name'])
                audits.extend(client_audits)
            console.print("\n[bold cyan]All Audit History[/bold cyan]\n")

        if not audits:
            console.print("[yellow]No audits found[/yellow]")
            return

        # Create table
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Audit ID", style="cyan")
        table.add_column("Date")
        table.add_column("Score", justify="right")
        table.add_column("Questions", justify="right")
        table.add_column("Issues", justify="right")

        for audit in audits:
            date_str = audit['audit_date'][:10] if audit['audit_date'] else "N/A"
            score = f"{audit['overall_score']:.1f}%" if audit['overall_score'] else "N/A"
            total_issues = (audit.get('critical_issues', 0) +
                          audit.get('moderate_issues', 0) +
                          audit.get('minor_issues', 0))

            table.add_row(
                audit['audit_id'][:20],
                date_str,
                score,
                str(audit.get('total_questions', 0)),
                str(total_issues)
            )

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logging.error(f"Failed to retrieve history: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
def clients():
    """List all clients"""
    try:
        engine = AuditEngine()
        clients_list = engine.list_all_clients()

        console.print("\n[bold cyan]All Clients[/bold cyan]\n")

        if not clients_list:
            console.print("[yellow]No clients found[/yellow]")
            return

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Company Name", style="cyan")
        table.add_column("Industry")
        table.add_column("Audits", justify="right")
        table.add_column("Last Audit")
        table.add_column("Last Score", justify="right")

        for client in clients_list:
            last_audit = client.get('last_audit_date', '')
            last_audit_str = last_audit[:10] if last_audit else "Never"
            last_score = f"{client['last_score']:.1f}%" if client.get('last_score') else "N/A"

            table.add_row(
                client['company_name'],
                client['industry'],
                str(client['audit_count']),
                last_audit_str,
                last_score
            )

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logging.error(f"Failed to list clients: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
@click.option('--audit-id', required=True, help='Audit ID to generate report for')
@click.option('--format', type=click.Choice(['docx', 'pdf']), default='docx',
              help='Report format (default: docx)')
def report(audit_id: str, format: str):
    """Generate report from an existing audit"""
    console.print(f"[yellow]Feature coming soon: Generate {format.upper()} report for {audit_id}[/yellow]")
    console.print("Reports are automatically generated after each audit")


@cli.command()
@click.option('--audit-ids', required=True, help='Comma-separated audit IDs to compare')
def compare(audit_ids: str):
    """Compare two audits"""
    try:
        ids = [id.strip() for id in audit_ids.split(',')]

        if len(ids) != 2:
            console.print("[red]Please provide exactly 2 audit IDs separated by comma[/red]")
            sys.exit(1)

        engine = AuditEngine()
        comparison = engine.compare_audits(ids[0], ids[1])

        console.print("\n[bold cyan]Audit Comparison[/bold cyan]\n")

        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Metric")
        table.add_column("Audit 1")
        table.add_column("Audit 2")

        table.add_row("Audit ID", comparison['audit1']['id'][:20], comparison['audit2']['id'][:20])
        table.add_row("Date", comparison['audit1']['date'][:10], comparison['audit2']['date'][:10])
        table.add_row("Company", comparison['audit1']['company'], comparison['audit2']['company'])
        table.add_row("Score", f"{comparison['audit1']['score']:.1f}%", f"{comparison['audit2']['score']:.1f}%")

        console.print(table)

        diff = comparison['score_difference']
        if diff > 0:
            console.print(f"\n[green]✓ Improvement: +{diff:.1f}%[/green]\n")
        elif diff < 0:
            console.print(f"\n[red]✗ Decline: {diff:.1f}%[/red]\n")
        else:
            console.print(f"\n[yellow]No change in score[/yellow]\n")

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logging.error(f"Comparison failed: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
def stats():
    """View overall audit statistics"""
    try:
        engine = AuditEngine()
        statistics = engine.get_statistics()

        console.print("\n[bold cyan]Audit System Statistics[/bold cyan]\n")

        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column(style="cyan bold")
        table.add_column()

        table.add_row("Total Audits:", str(statistics['total_audits']))
        table.add_row("Total Clients:", str(statistics['total_clients']))
        table.add_row("Average Score:", f"{statistics['average_score']:.1f}%")
        table.add_row("Recent Audits (30 days):", str(statistics['recent_audits_30_days']))

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logging.error(f"Failed to get statistics: {e}", exc_info=True)
        sys.exit(1)


@cli.command()
@click.argument('question')
@click.option('--systems', help='Comma-separated list of systems to test (chatgpt,claude,perplexity)')
def test(question: str, systems: str):
    """Quick test a single question across AI systems"""
    try:
        # Parse systems
        system_list = None
        if systems:
            system_names = [s.strip().upper() for s in systems.split(',')]
            system_list = [AISystemType[name] for name in system_names
                          if name in AISystemType.__members__]

        # Run test
        results = asyncio.run(run_quick_test(question, system_list))

        console.print(f"\n[bold green]Test complete![/bold green]\n")

    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logging.error(f"Test failed: {e}", exc_info=True)
        sys.exit(1)


def main():
    """Main entry point"""
    try:
        cli()
    except Exception as e:
        console.print(f"[red]Fatal error: {str(e)}[/red]")
        logging.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
