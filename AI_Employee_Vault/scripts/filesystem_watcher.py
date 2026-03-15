"""
File System Watcher - Monitors a drop folder for new files.

This watcher monitors the Inbox folder for new files dropped by the user.
When a new file is detected, it creates a corresponding .md action file
in the Needs_Action folder for Claude Code to process.

This is the simplest watcher to set up and perfect for Bronze tier.
"""

import time
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from base_watcher import BaseWatcher


class FileDropHandler(FileSystemEventHandler):
    """Handles file system events for the drop folder."""
    
    def __init__(self, watcher: 'FileSystemWatcher'):
        self.watcher = watcher
        self.logger = watcher.logger
    
    def on_created(self, event):
        """Called when a file or directory is created."""
        if event.is_directory:
            return
        
        self.logger.info(f'New file detected: {event.src_path}')
        self.watcher.process_new_file(Path(event.src_path))


class FileSystemWatcher(BaseWatcher):
    """
    Watches the Inbox folder for new files using watchdog.
    
    When a file is dropped into the Inbox folder, this watcher:
    1. Calculates a hash to track processed files
    2. Creates a .md action file in Needs_Action
    3. Logs the event for audit purposes
    """
    
    def __init__(self, vault_path: str, check_interval: int = 5):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            check_interval: How often to check (in seconds, default 5 for file watcher)
        """
        super().__init__(vault_path, check_interval)
        self.file_hashes: Dict[str, str] = {}
        self.observer: Optional[Observer] = None
        self.pending_files: List[Path] = []
        
        # Load existing file hashes to avoid reprocessing on restart
        self._load_existing_hashes()
    
    def _load_existing_hashes(self):
        """Load hashes of existing files in Inbox to avoid reprocessing."""
        for file_path in self.inbox.iterdir():
            if file_path.is_file() and not file_path.suffix == '.md':
                file_hash = self._calculate_hash(file_path)
                self.file_hashes[str(file_path)] = file_hash
                self.logger.debug(f'Loaded existing file: {file_path.name}')
    
    def _calculate_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file for deduplication."""
        hash_md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def check_for_updates(self) -> List[Path]:
        """
        Check for new files in the inbox.
        
        This is called by the base class run loop, but for the file watcher,
        most detection happens via the event handler. This is a fallback.
        """
        new_files = []
        for file_path in self.inbox.iterdir():
            if file_path.is_file() and not file_path.suffix == '.md':
                file_hash = self._calculate_hash(file_path)
                if str(file_path) not in self.file_hashes:
                    new_files.append(file_path)
                    self.file_hashes[str(file_path)] = file_hash
        return new_files
    
    def process_new_file(self, file_path: Path):
        """
        Process a newly detected file.
        
        Args:
            file_path: Path to the new file
        """
        # Check if already processed
        if str(file_path) in self.file_hashes:
            self.logger.debug(f'File already processed: {file_path.name}')
            return
        
        # Calculate and store hash
        file_hash = self._calculate_hash(file_path)
        self.file_hashes[str(file_path)] = file_hash
        
        # Create action file
        self.create_action_file(file_path)
    
    def create_action_file(self, file_path: Path) -> Optional[Path]:
        """
        Create a .md action file for the dropped file.
        
        Args:
            file_path: Path to the dropped file
            
        Returns:
            Path to the created action file
        """
        try:
            # Get file metadata
            stat = file_path.stat()
            file_size = stat.st_size
            created_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_ctime))
            modified_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_mtime))
            
            # Generate unique ID from file hash
            file_id = file_hash[:8] if (file_hash := self.file_hashes.get(str(file_path))) else 'unknown'
            
            # Determine priority based on filename keywords
            filename_lower = file_path.name.lower()
            priority = 'high' if any(kw in filename_lower for kw in ['urgent', 'asap', 'invoice', 'payment']) else 'medium'
            
            # Create action file content
            content = f'''---
type: file_drop
original_name: {file_path.name}
file_id: {file_id}
size: {file_size}
size_human: {self._format_size(file_size)}
received: {self.get_timestamp()}
created: {created_time}
modified: {modified_time}
priority: {priority}
status: pending
---

# File Drop for Processing

## Original File
- **Name**: {file_path.name}
- **Size**: {self._format_size(file_size)}
- **Created**: {created_time}
- **Modified**: {modified_time}

## File Location
- **Inbox Path**: `{file_path}`
- **Action File**: `{self.needs_action / f'FILE_{file_id}.md'}`

## Suggested Actions
- [ ] Review file contents
- [ ] Categorize (invoice, document, image, etc.)
- [ ] Take appropriate action
- [ ] Move original to appropriate folder
- [ ] Move this file to /Done when complete

## Notes
_Add your notes here_

---
*Created by FileSystemWatcher v0.1*
'''
            
            # Create action file
            action_file = self.needs_action / f'FILE_{file_id}.md'
            action_file.write_text(content, encoding='utf-8')
            
            self.logger.info(f'Created action file for: {file_path.name} -> {action_file.name}')
            return action_file
            
        except Exception as e:
            self.logger.error(f'Error creating action file for {file_path}: {e}')
            return None
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def run(self):
        """
        Main run loop using watchdog observer.
        
        Starts the observer and monitors for file creation events.
        """
        self.running = True
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Watching folder: {self.inbox}')
        
        # Setup watchdog observer
        event_handler = FileDropHandler(self)
        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.inbox), recursive=False)
        self.observer.start()
        self.logger.info('File system observer started')
        
        try:
            while self.running:
                time.sleep(1)
                
                # Also check for any files that might have been missed
                new_files = self.check_for_updates()
                for file_path in new_files:
                    self.create_action_file(file_path)
                    
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} interrupted by user')
        finally:
            if self.observer:
                self.observer.stop()
                self.observer.join()
            self.running = False
            self.logger.info(f'{self.__class__.__name__} stopped')
    
    def stop(self):
        """Signal the watcher to stop running."""
        self.running = False
        self.logger.info(f'Stopping {self.__class__.__name__}...')


def main():
    """Entry point for running the file system watcher."""
    import argparse
    
    parser = argparse.ArgumentParser(description='File System Watcher for AI Employee')
    parser.add_argument(
        '--vault-path',
        type=str,
        default='.',
        help='Path to the Obsidian vault (default: current directory)'
    )
    parser.add_argument(
        '--check-interval',
        type=int,
        default=5,
        help='Check interval in seconds (default: 5)'
    )
    
    args = parser.parse_args()
    
    watcher = FileSystemWatcher(
        vault_path=args.vault_path,
        check_interval=args.check_interval
    )
    watcher.run()


if __name__ == '__main__':
    main()
