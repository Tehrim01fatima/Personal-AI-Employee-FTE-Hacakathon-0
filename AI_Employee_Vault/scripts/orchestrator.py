"""
Orchestrator - Master process for the AI Employee.

The orchestrator:
1. Monitors the Needs_Action folder for new items
2. Triggers Qwen Code to process pending items
3. Updates the Dashboard.md with current stats
4. Manages the overall workflow

For Bronze tier, this is a simple trigger-based orchestrator that
can be run manually or scheduled via cron/Task Scheduler.
"""

import subprocess
import logging
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import argparse


class Orchestrator:
    """
    Main orchestrator for the AI Employee system.

    Coordinates between watchers, Qwen Code, and the vault.
    """
    
    def __init__(self, vault_path: str, log_file: Optional[str] = None):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            log_file: Optional path to log file
        """
        self.vault_path = Path(vault_path).resolve()
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure directories exist
        for directory in [self.needs_action, self.done, self.plans, 
                          self.pending_approval, self.approved, self.logs]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger('Orchestrator')
        self.logger.setLevel(logging.INFO)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        ch.setFormatter(formatter)
        self.logger.addHandler(ch)
        
        # File handler (optional)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            fh = logging.FileHandler(log_path)
            fh.setLevel(logging.DEBUG)
            fh.setFormatter(formatter)
            self.logger.addHandler(fh)
    
    def get_pending_items(self) -> List[Path]:
        """Get list of pending action files in Needs_Action folder."""
        if not self.needs_action.exists():
            return []
        
        pending = []
        for file_path in self.needs_action.iterdir():
            if file_path.is_file() and file_path.suffix == '.md':
                # Skip if already being processed
                if not file_path.name.startswith('~'):
                    pending.append(file_path)
        
        return sorted(pending, key=lambda x: x.stat().st_ctime)
    
    def get_approval_requests(self) -> List[Path]:
        """Get list of approval requests in Pending_Approval folder."""
        if not self.pending_approval.exists():
            return []
        
        return [f for f in self.pending_approval.iterdir() 
                if f.is_file() and f.suffix == '.md']
    
    def get_approved_items(self) -> List[Path]:
        """Get list of approved items ready for action."""
        if not self.approved.exists():
            return []
        
        return [f for f in self.approved.iterdir() 
                if f.is_file() and f.suffix == '.md']
    
    def update_dashboard(self):
        """Update the Dashboard.md with current statistics."""
        if not self.dashboard.exists():
            self.logger.warning(f'Dashboard not found: {self.dashboard}')
            return
        
        try:
            pending_count = len(self.get_pending_items())
            approval_count = len(self.get_approval_requests())
            approved_count = len(self.get_approved_items())
            
            # Count completed items today
            done_count = 0
            if self.done.exists():
                today = datetime.now().strftime('%Y-%m-%d')
                for file_path in self.done.iterdir():
                    if file_path.is_file():
                        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                        if mtime.strftime('%Y-%m-%d') == today:
                            done_count += 1
            
            # Read current dashboard
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update stats in the dashboard
            lines = content.split('\n')
            new_lines = []
            in_stats = False
            
            for line in lines:
                if '| Pending Actions |' in line:
                    new_lines.append(f'| Pending Actions | {pending_count} |')
                elif '| In Progress |' in line:
                    new_lines.append(f'| In Progress | 0 |')
                elif '| Awaiting Approval |' in line:
                    new_lines.append(f'| Awaiting Approval | {approval_count} |')
                elif '| Completed Today |' in line:
                    new_lines.append(f'| Completed Today | {done_count} |')
                elif '| **Unprocessed Items** |' in line or '| **Unprocessed Items**: |' in line:
                    new_lines.append(f'- **Unprocessed Items**: {pending_count}')
                else:
                    new_lines.append(line)
            
            # Remove any existing "Last updated" footer lines and add single timestamp
            filtered_lines = []
            for line in new_lines:
                if not line.strip().startswith('*Last updated:'):
                    filtered_lines.append(line)
            filtered_lines.append(f'\n*Last updated: {datetime.now().isoformat()}*')
            
            # Write updated dashboard
            self.dashboard.write_text('\n'.join(filtered_lines), encoding='utf-8')
            self.logger.info(f'Dashboard updated: {pending_count} pending, {done_count} completed today')
            
        except Exception as e:
            self.logger.error(f'Error updating dashboard: {e}')
    
    def process_pending_items(self, dry_run: bool = False):
        """
        Process all pending items in Needs_Action folder.
        
        Args:
            dry_run: If True, only log what would be done without executing
        """
        pending = self.get_pending_items()
        
        if not pending:
            self.logger.info('No pending items to process')
            return
        
        self.logger.info(f'Found {len(pending)} pending item(s) to process')
        
        for item in pending:
            self.logger.info(f'Processing: {item.name}')
            
            if dry_run:
                self.logger.info(f'  [DRY RUN] Would process: {item.name}')
                continue
            
            # Move to In_Progress (optional, for tracking)
            # For Bronze tier, we'll just process in place

        # Trigger Qwen Code to process all pending items
        self.trigger_qwen(dry_run=dry_run)

    def trigger_qwen(self, prompt: Optional[str] = None, dry_run: bool = False):
        """
        Trigger Qwen Code to process the vault.

        Args:
            prompt: Optional custom prompt (default: process Needs_Action)
            dry_run: If True, only log what would be done
        """
        default_prompt = '''
You are the AI Employee (Bronze Tier). Process all items in the /Needs_Action folder.

For each item:
1. Read and understand what action is needed
2. Check Company_Handbook.md for rules of engagement
3. Create a plan in /Plans if multiple steps are needed
4. For sensitive actions (payments, sending messages), create an approval request in /Pending_Approval
5. For simple actions, complete them and move the file to /Done
6. Update Dashboard.md with your actions

Remember:
- Always be polite and professional
- Flag payments over $500 for approval
- Log all actions
- When in doubt, ask for human input

Start by reading the Company_Handbook.md and Business_Goals.md to understand the rules.
'''

        prompt = prompt or default_prompt

        if dry_run:
            self.logger.info(f'[DRY RUN] Would trigger Qwen Code with prompt')
            self.logger.info(f'Prompt preview: {prompt[:200]}...')
            return

        self.logger.info('Triggering Qwen Code...')

        try:
            # Change to vault directory and run Qwen Code
            # Using -y for auto-approve and --max-session-turns to limit execution
            # This allows Qwen to work autonomously and then exit

            import platform
            import os
            
            # Create a temporary script to run Qwen with our prompt
            temp_script = self.vault_path / 'temp_qwen_prompt.txt'
            temp_script.write_text(prompt, encoding='utf-8')
            
            # Build Qwen command with auto-approve and turn limit
            if platform.system() == 'Windows':
                # On Windows, use input redirection with type command
                # -y: Auto-approve all actions (YOLO mode)
                # --max-session-turns 10: Limit to 10 turns then exit
                cmd = f'type "{temp_script}" | qwen -y --max-session-turns 10'
                result = subprocess.run(
                    cmd,
                    cwd=str(self.vault_path),
                    capture_output=True,
                    text=True,
                    timeout=300,  # 5 minute timeout
                    shell=True
                )
            else:
                # On Unix-like systems
                cmd = f'cat "{temp_script}" | qwen -y --max-session-turns 10'
                result = subprocess.run(
                    cmd,
                    cwd=str(self.vault_path),
                    capture_output=True,
                    text=True,
                    timeout=300,
                    shell=True
                )

            # Clean up temp script
            try:
                temp_script.unlink()
            except:
                pass

            # Log the output
            if result.stdout:
                self.logger.info(f'Qwen output: {result.stdout[:500]}...')
            if result.stderr:
                self.logger.warning(f'Qwen errors: {result.stderr[:500]}...')

            self.logger.info('Qwen Code processing complete')

        except subprocess.TimeoutExpired:
            self.logger.error('Qwen Code timed out after 5 minutes')
        except FileNotFoundError:
            self.logger.error('Qwen Code not found. Make sure it is installed.')
        except Exception as e:
            self.logger.error(f'Error triggering Qwen Code: {e}')
    
    def log_action(self, action_type: str, details: dict):
        """
        Log an action to the logs folder.
        
        Args:
            action_type: Type of action (e.g., 'email_send', 'file_process')
            details: Dictionary of action details
        """
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            log_file = self.logs / f'{today}.json'
            
            # Load existing logs or create new
            if log_file.exists():
                logs = json.loads(log_file.read_text(encoding='utf-8'))
            else:
                logs = []
            
            # Add new log entry
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': action_type,
                'actor': 'orchestrator',
                'details': details,
                'result': 'success'
            }
            logs.append(log_entry)
            
            # Write updated logs
            log_file.write_text(json.dumps(logs, indent=2), encoding='utf-8')
            
        except Exception as e:
            self.logger.error(f'Error logging action: {e}')
    
    def run(self, dry_run: bool = False):
        """
        Main orchestration run.
        
        Args:
            dry_run: If True, only log what would be done
        """
        self.logger.info('=' * 50)
        self.logger.info('Starting AI Employee Orchestrator')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info('=' * 50)
        
        # Update dashboard with current stats
        self.update_dashboard()
        
        # Process pending items
        self.process_pending_items(dry_run=dry_run)
        
        # Update dashboard again after processing
        self.update_dashboard()
        
        self.logger.info('Orchestration complete')


def main():
    """Entry point for the orchestrator."""
    parser = argparse.ArgumentParser(description='AI Employee Orchestrator')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='.',
        help='Path to the Obsidian vault (default: current directory)'
    )
    parser.add_argument(
        '--log-file',
        type=str,
        default=None,
        help='Path to log file'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without executing'
    )
    parser.add_argument(
        '--prompt',
        type=str,
        default=None,
        help='Custom prompt for Qwen Code'
    )
    
    args = parser.parse_args()
    
    orchestrator = Orchestrator(
        vault_path=args.vault_path,
        log_file=args.log_file
    )
    orchestrator.run(dry_run=args.dry_run)


if __name__ == '__main__':
    main()
