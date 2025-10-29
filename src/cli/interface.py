"""Rich-based CLI interface for Cleye."""

import os
from typing import List, Optional, Tuple
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich.text import Text
from rich import box

from .menus import MenuDefinitions


class CLIManager:
    """Rich-based CLI interface manager."""
    
    def __init__(self):
        self.console = Console()
        self.menus = MenuDefinitions()
        self.import_path: Optional[str] = None
        self.export_path: Optional[str] = None
        
    def display_welcome(self):
        """Display welcome message with Rich styling."""
        welcome_text = Text("Cleye - Python Code Extractor", style="bold blue")
        subtitle = Text("Interactive CLI for extracting Python code from chat logs", style="italic")
        
        panel = Panel.fit(
            f"{welcome_text}\n{subtitle}",
            border_style="blue",
            box=box.DOUBLE
        )
        self.console.print(panel)
        self.console.print()
        
    def display_main_menu(self) -> str:
        """Display main menu and get user choice."""
        table = Table(title="Main Menu", box=box.ROUNDED)
        table.add_column("Option", style="cyan", no_wrap=True)
        table.add_column("Description", style="white")
        
        options = [
            ("1", "Extract Python code from chat logs"),
            ("2", "Set import/export paths"),
            ("3", "Show current paths"),
            ("4", "Exit")
        ]
        
        for option, description in options:
            table.add_row(option, description)
            
        self.console.print(table)
        return Prompt.ask("\n[bold cyan]Select an option[/bold cyan]", choices=["1", "2", "3", "4"])
        
    def prompt_paths(self) -> Tuple[str, str]:
        """Prompt user for import and export paths."""
        self.console.print("\n[bold yellow]Path Configuration[/bold yellow]")
        
        while True:
            import_path = Prompt.ask("Enter directory to search for chat logs")
            if os.path.isdir(import_path):
                break
            self.console.print("[red]Invalid directory. Please try again.[/red]")
            
        while True:
            export_path = Prompt.ask("Enter directory to save extracted code")
            if os.path.isdir(export_path):
                break
            self.console.print("[red]Invalid directory. Please try again.[/red]")
            
        self.import_path = import_path
        self.export_path = export_path
        
        self.console.print(f"[green]✓[/green] Import path: [cyan]{import_path}[/cyan]")
        self.console.print(f"[green]✓[/green] Export path: [cyan]{export_path}[/cyan]")
        
        return import_path, export_path
        
    def show_current_paths(self):
        """Display current import and export paths."""
        if not self.import_path or not self.export_path:
            self.console.print("[yellow]No paths configured. Please set them first.[/yellow]")
            return
            
        table = Table(title="Current Configuration", box=box.ROUNDED)
        table.add_column("Type", style="cyan")
        table.add_column("Path", style="white")
        
        table.add_row("Import Path", self.import_path)
        table.add_row("Export Path", self.export_path)
        
        self.console.print(table)
        
    def display_extraction_results(self, results: List[dict]):
        """Display code extraction results."""
        if not results:
            self.console.print("[yellow]No Python code found in the specified files.[/yellow]")
            return
            
        table = Table(title="Extraction Results", box=box.ROUNDED)
        table.add_column("File", style="cyan")
        table.add_column("Code Blocks", style="green", justify="center")
        table.add_column("Status", style="white")
        
        for result in results:
            status = "✓ Extracted" if result["code_blocks"] else "✗ No code found"
            table.add_row(
                os.path.basename(result["file"]),
                str(len(result["code_blocks"])),
                status
            )
            
        self.console.print(table)
        
    def confirm_exit(self) -> bool:
        """Ask user to confirm exit."""
        return Confirm.ask("\n[bold red]Are you sure you want to exit?[/bold red]")
        
    def display_error(self, message: str):
        """Display error message."""
        self.console.print(f"[red]Error: {message}[/red]")
        
    def display_success(self, message: str):
        """Display success message."""
        self.console.print(f"[green]✓ {message}[/green]")
        
    def display_info(self, message: str):
        """Display info message."""
        self.console.print(f"[blue]ℹ {message}[/blue]")
