"""
Terminal UI for AI Audit System
Interactive prompts to collect audit configuration
"""

import questionary
from questionary import Style
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from typing import List, Optional
from datetime import datetime

from src.core.models import (
    CompanyProfile, TestQuestion, AuditConfiguration,
    IndustryType, AISystemType, QuestionPriority
)
from src.config.settings import INDUSTRY_QUESTION_TEMPLATES, DEFAULT_AI_SYSTEMS


# Custom styling
custom_style = Style([
    ('question', 'bold'),
    ('answer', 'fg:#00aa00 bold'),
    ('pointer', 'fg:#00aa00 bold'),
    ('highlighted', 'fg:#00aa00 bold'),
    ('selected', 'fg:#00aa00'),
    ('separator', 'fg:#cc5454'),
    ('instruction', 'fg:#858585'),
    ('text', 'fg:#ffffff'),
])

console = Console()


class AuditConfigCollector:
    """Collects audit configuration through interactive prompts"""

    def __init__(self):
        self.console = console

    def show_welcome(self):
        """Display welcome banner"""
        banner = """
[bold cyan]╔══════════════════════════════════════════════════════════╗
║                                                          ║
║         AI ACCURACY AUDIT SYSTEM                         ║
║         Professional Quarterly Audits                    ║
║         Worth $750 - $1,500 per audit                    ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝[/bold cyan]

[yellow]This tool will help you conduct a comprehensive AI accuracy audit
for your client's business. The audit will:[/yellow]

  ✓ Test how AI systems understand the business
  ✓ Identify gaps and inaccuracies
  ✓ Provide actionable recommendations
  ✓ Track progress over time

[bold]Let's get started![/bold]
        """
        self.console.print(banner)

    def collect_company_profile(self) -> CompanyProfile:
        """Collect company information"""
        self.console.print("\n[bold cyan]Step 1: Company Information[/bold cyan]\n")

        company_name = questionary.text(
            "Company name:",
            style=custom_style
        ).ask()

        industry = questionary.select(
            "Industry:",
            choices=[
                "SaaS / Software",
                "E-commerce / Retail",
                "Professional Services",
                "Healthcare",
                "Technology",
                "Finance",
                "Education",
                "Manufacturing",
                "Other / General"
            ],
            style=custom_style
        ).ask()

        industry_map = {
            "SaaS / Software": IndustryType.SAAS,
            "E-commerce / Retail": IndustryType.ECOMMERCE,
            "Professional Services": IndustryType.PROFESSIONAL_SERVICES,
            "Healthcare": IndustryType.HEALTHCARE,
            "Technology": IndustryType.TECHNOLOGY,
            "Finance": IndustryType.FINANCE,
            "Education": IndustryType.EDUCATION,
            "Manufacturing": IndustryType.MANUFACTURING,
            "Other / General": IndustryType.DEFAULT,
        }

        website = questionary.text(
            "Company website (optional, press Enter to skip):",
            style=custom_style
        ).ask()

        description = questionary.text(
            "Brief company description:",
            style=custom_style
        ).ask()

        # Collect key products/services
        products_services = []
        self.console.print("\n[yellow]Add key products or services (Enter blank to finish):[/yellow]")
        while True:
            product = questionary.text(
                f"  Product/Service #{len(products_services) + 1}:",
                style=custom_style
            ).ask()
            if not product or product.strip() == "":
                break
            products_services.append(product)
            if len(products_services) >= 5:
                self.console.print("[yellow]  (Maximum 5 reached)[/yellow]")
                break

        # Collect unique value propositions
        self.console.print("\n[yellow]What makes this company unique? (2-3 key differentiators)[/yellow]")
        value_props = []
        for i in range(3):
            prop = questionary.text(
                f"  Differentiator #{i + 1}:",
                style=custom_style
            ).ask()
            if prop and prop.strip():
                value_props.append(prop)

        profile = CompanyProfile(
            company_name=company_name,
            industry=industry_map[industry],
            website=website if website else None,
            description=description,
            key_products_services=products_services,
            unique_value_props=value_props
        )

        # Display summary
        self.console.print("\n[bold green]✓ Company Profile Created[/bold green]")
        self._display_profile_summary(profile)

        return profile

    def _display_profile_summary(self, profile: CompanyProfile):
        """Display company profile summary"""
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column(style="cyan")
        table.add_column()

        table.add_row("Company:", f"[bold]{profile.company_name}[/bold]")
        table.add_row("Industry:", profile.industry.value)
        if profile.website:
            table.add_row("Website:", profile.website)
        table.add_row("Description:", profile.description)

        if profile.key_products_services:
            table.add_row("Products/Services:", ", ".join(profile.key_products_services))

        if profile.unique_value_props:
            table.add_row("Differentiators:", "\n".join(f"• {p}" for p in profile.unique_value_props))

        self.console.print(table)

    def collect_test_questions(self, company_profile: CompanyProfile) -> List[TestQuestion]:
        """Collect or generate test questions"""
        self.console.print("\n[bold cyan]Step 2: Test Questions[/bold cyan]\n")

        # Get template questions for industry
        industry_key = company_profile.industry.value
        if industry_key not in INDUSTRY_QUESTION_TEMPLATES:
            industry_key = "default"

        template_questions = INDUSTRY_QUESTION_TEMPLATES[industry_key].copy()
        if industry_key != "default":
            template_questions.extend(INDUSTRY_QUESTION_TEMPLATES["default"])

        # Format questions with company name
        formatted_questions = [
            q.format(company=company_profile.company_name)
            for q in template_questions
        ]

        self.console.print(f"[yellow]We have {len(formatted_questions)} template questions for {company_profile.industry.value} businesses.[/yellow]")

        use_templates = questionary.confirm(
            "Would you like to review and select template questions?",
            default=True,
            style=custom_style
        ).ask()

        selected_questions = []

        if use_templates:
            # Let user select questions
            selected = questionary.checkbox(
                "Select questions to include (use Space to select, Enter to confirm):",
                choices=formatted_questions,
                style=custom_style
            ).ask()

            selected_questions = selected

        # Offer to add custom questions
        self.console.print(f"\n[yellow]You have {len(selected_questions)} questions selected.[/yellow]")

        add_custom = questionary.confirm(
            "Would you like to add custom questions?",
            default=True,
            style=custom_style
        ).ask()

        if add_custom:
            self.console.print("\n[yellow]Add custom questions (Enter blank question to finish):[/yellow]")
            while True:
                question = questionary.text(
                    f"  Custom Question #{len(selected_questions) + 1}:",
                    style=custom_style
                ).ask()

                if not question or question.strip() == "":
                    break

                selected_questions.append(question)

        # Now collect expected answers for all questions
        self.console.print("\n[bold yellow]Now, provide the expected answer for each question.[/bold yellow]")
        self.console.print("[yellow]These are the GROUND TRUTH answers that AI systems will be scored against.[/yellow]\n")

        test_questions = []

        for i, question in enumerate(selected_questions, 1):
            self.console.print(f"\n[cyan]Question {i} of {len(selected_questions)}:[/cyan]")
            self.console.print(f"[bold]{question}[/bold]\n")

            expected_answer = questionary.text(
                "Expected answer:",
                style=custom_style,
                multiline=False
            ).ask()

            priority = questionary.select(
                "Question priority:",
                choices=["Critical", "High", "Medium", "Low"],
                default="Medium",
                style=custom_style
            ).ask()

            priority_map = {
                "Critical": QuestionPriority.CRITICAL,
                "High": QuestionPriority.HIGH,
                "Medium": QuestionPriority.MEDIUM,
                "Low": QuestionPriority.LOW,
            }

            category = questionary.select(
                "Question category:",
                choices=["General", "Products/Services", "Company Info", "Pricing", "Contact", "Culture", "Other"],
                default="General",
                style=custom_style
            ).ask()

            test_questions.append(TestQuestion(
                question=question,
                expected_answer=expected_answer,
                priority=priority_map[priority],
                category=category
            ))

        self.console.print(f"\n[bold green]✓ {len(test_questions)} Test Questions Created[/bold green]")

        return test_questions

    def select_ai_systems(self) -> List[AISystemType]:
        """Select which AI systems to test"""
        self.console.print("\n[bold cyan]Step 3: AI Systems to Test[/bold cyan]\n")

        available_systems = [
            ("Perplexity AI", AISystemType.PERPLEXITY),
            ("ChatGPT (OpenAI)", AISystemType.CHATGPT),
            ("Claude (Anthropic)", AISystemType.CLAUDE),
            ("Gemini (Google)", AISystemType.GEMINI),
            ("Bing Copilot", AISystemType.BING_COPILOT),
            ("You.com", AISystemType.YOU_COM),
        ]

        self.console.print("[yellow]Select which AI systems to test against your questions.[/yellow]")
        self.console.print("[yellow]Note: Systems without API keys will be simulated.[/yellow]\n")

        selected = questionary.checkbox(
            "Select AI systems:",
            choices=[name for name, _ in available_systems],
            default=["Perplexity AI", "ChatGPT (OpenAI)", "Claude (Anthropic)"],
            style=custom_style
        ).ask()

        system_map = {name: system_type for name, system_type in available_systems}
        selected_systems = [system_map[name] for name in selected]

        self.console.print(f"\n[bold green]✓ {len(selected_systems)} AI Systems Selected[/bold green]")

        return selected_systems

    def configure_audit_settings(self) -> dict:
        """Configure audit-specific settings"""
        self.console.print("\n[bold cyan]Step 4: Audit Settings[/bold cyan]\n")

        accuracy_threshold = questionary.text(
            "Minimum acceptable accuracy score (0-100):",
            default="80",
            style=custom_style
        ).ask()

        consistency_runs = questionary.text(
            "Number of test runs per question (for consistency testing):",
            default="3",
            style=custom_style
        ).ask()

        include_screenshots = questionary.confirm(
            "Include AI response screenshots in report? (adds time to audit)",
            default=False,
            style=custom_style
        ).ask()

        return {
            "accuracy_threshold": float(accuracy_threshold),
            "consistency_runs": int(consistency_runs),
            "include_screenshots": include_screenshots
        }

    def create_audit_configuration(self) -> AuditConfiguration:
        """Complete workflow to create audit configuration"""
        self.show_welcome()

        # Step 1: Company profile
        company_profile = self.collect_company_profile()

        # Step 2: Test questions
        test_questions = self.collect_test_questions(company_profile)

        # Step 3: AI systems
        ai_systems = self.select_ai_systems()

        # Step 4: Settings
        settings = self.configure_audit_settings()

        # Create configuration
        config = AuditConfiguration(
            company_profile=company_profile,
            test_questions=test_questions,
            ai_systems_to_test=ai_systems,
            accuracy_threshold=settings["accuracy_threshold"],
            consistency_runs=settings["consistency_runs"],
            include_screenshots=settings["include_screenshots"]
        )

        # Final summary
        self.console.print("\n[bold green]═══════════════════════════════════════════════════════════[/bold green]")
        self.console.print("[bold green]           Audit Configuration Complete!                    [/bold green]")
        self.console.print("[bold green]═══════════════════════════════════════════════════════════[/bold green]\n")

        summary_table = Table(show_header=False, box=None, padding=(0, 2))
        summary_table.add_column(style="cyan bold")
        summary_table.add_column()

        summary_table.add_row("Company:", company_profile.company_name)
        summary_table.add_row("Questions:", str(len(test_questions)))
        summary_table.add_row("AI Systems:", str(len(ai_systems)))
        summary_table.add_row("Total Tests:", str(len(test_questions) * len(ai_systems) * settings["consistency_runs"]))
        summary_table.add_row("Threshold:", f"{settings['accuracy_threshold']}%")

        self.console.print(summary_table)

        ready = questionary.confirm(
            "\nReady to start the audit?",
            default=True,
            style=custom_style
        ).ask()

        if not ready:
            self.console.print("[yellow]Audit cancelled.[/yellow]")
            exit(0)

        return config


def show_progress_bar(total: int, description: str = "Processing"):
    """Create and return a progress bar"""
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        console=console
    )
