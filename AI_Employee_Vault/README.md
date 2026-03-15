# AI Employee - Bronze Tier

> **Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

This is a **Bronze Tier** implementation of the Personal AI Employee from the Hackathon 0 blueprint. It provides the foundational layer for an autonomous AI agent that manages your personal and business affairs using Qwen Code and Obsidian.

## What This Does

The AI Employee:
- 📥 **Watches** for new files dropped into the Inbox folder
- 🧠 **Processes** items using Qwen Code for reasoning
- ✅ **Creates** action plans and approval requests
- 📊 **Updates** a real-time dashboard of pending/completed tasks

## Quick Start

### Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| [Qwen Code](https://github.com/QwenLM/Qwen) | Latest | AI reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |
| [Node.js](https://nodejs.org/) | v24+ LTS | For Qwen Code |

### Installation

1. **Install Python dependencies:**

```bash
cd AI_Employee_Vault/scripts
pip install -r requirements.txt
```

2. **Verify Qwen Code is installed:**

```bash
qwen --version
```

3. **Open the vault in Obsidian:**
   - Launch Obsidian
   - Click "Open folder as vault"
   - Select the `AI_Employee_Vault` folder

## Usage

### Step 1: Start the File System Watcher

The watcher monitors the `Inbox` folder for new files:

```bash
cd AI_Employee_Vault/scripts
python filesystem_watcher.py --vault-path ..
```

Keep this running in a terminal window. It will:
- Watch for new files in `./Inbox/`
- Create `.md` action files in `./Needs_Action/`
- Log all activity

### Step 2: Run the Orchestrator

In a new terminal, trigger Qwen Code to process pending items:

```bash
cd AI_Employee_Vault/scripts
python orchestrator.py --vault-path ..
```

This will:
- Check `./Needs_Action/` for pending items
- Trigger Qwen Code with appropriate prompts
- Update `Dashboard.md` with current stats

### Step 3: Test the Workflow

1. **Drop a test file** into the `Inbox` folder:
   ```
   AI_Employee_Vault/Inbox/test_document.txt
   ```

2. **Watch the watcher** create an action file in `Needs_Action/`

3. **Run the orchestrator** to process it with Qwen Code

4. **Review** the plan Qwen creates in `Plans/`

5. **Approve** any actions in `Pending_Approval/` by moving them to `Approved/`

## Folder Structure

```
AI_Employee_Vault/
├── Dashboard.md           # Real-time status dashboard
├── Company_Handbook.md    # Rules of engagement
├── Business_Goals.md      # Your objectives
├── Inbox/                 # Drop files here for processing
├── Needs_Action/          # Items awaiting processing
├── Plans/                 # Claude's action plans
├── Pending_Approval/      # Awaiting your decision
├── Approved/              # Ready for execution
├── Rejected/              # Declined actions
├── Done/                  # Completed tasks
├── Logs/                  # Audit logs
├── Accounting/            # Financial records
├── Briefings/             # CEO briefings (future)
└── scripts/               # Python scripts
    ├── base_watcher.py
    ├── filesystem_watcher.py
    ├── orchestrator.py
    └── requirements.txt
```

## Commands Reference

### File System Watcher

```bash
# Basic usage
python filesystem_watcher.py --vault-path /path/to/vault

# Custom check interval (default: 5 seconds)
python filesystem_watcher.py --vault-path .. --check-interval 10
```

### Orchestrator

```bash
# Basic usage
python orchestrator.py --vault-path /path/to/vault

# Dry run (see what would happen)
python orchestrator.py --vault-path .. --dry-run

# Custom prompt for Qwen
python orchestrator.py --vault-path .. --prompt "Your custom prompt here"

# With logging
python orchestrator.py --vault-path .. --log-file ../Logs/orchestrator.log
```

## Scheduling (Optional)

### Windows Task Scheduler

Run the orchestrator every hour:

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Daily, repeat every 1 hour
4. Action: Start a program
   - Program: `python.exe`
   - Arguments: `orchestrator.py --vault-path C:\path\to\AI_Employee_Vault`

### macOS/Linux Cron

Add to crontab (`crontab -e`):

```bash
# Run orchestrator every hour
0 * * * * cd /path/to/AI_Employee_Vault/scripts && python orchestrator.py --vault-path ..
```

## Bronze Tier Deliverables Checklist

- [x] Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- [x] One working Watcher script (File System Watcher)
- [x] Claude Code integration via orchestrator
- [x] Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- [ ] _Optional: Implement as Agent Skills_

## Next Steps (Silver Tier)

To upgrade to Silver Tier, add:
- [ ] Gmail Watcher for email monitoring
- [ ] WhatsApp Watcher for message monitoring
- [ ] MCP server for sending emails
- [ ] Human-in-the-loop approval workflow
- [ ] Scheduled daily briefings

## Troubleshooting

### "Qwen Code not found"

Ensure Qwen Code is installed and available in your PATH.

### Watcher doesn't detect files

- Ensure the `Inbox` folder exists
- Check that the watcher is running (look for log output)
- Verify file permissions allow reading the folder

### Orchestrator doesn't process items

- Check that Claude Code is installed and working
- Verify the vault path is correct
- Look for error messages in the log output

## Security Notes

⚠️ **Important Security Practices:**

1. **Never commit credentials** - Add `.env` files to `.gitignore`
2. **Use environment variables** for API keys
3. **Review approval requests** before moving to `/Approved`
4. **Check logs regularly** in `/Logs`

## Resources

- [Hackathon Blueprint](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Qwen Code GitHub](https://github.com/QwenLM/Qwen)
- [Obsidian Help](https://help.obsidian.md)
- [Watchdog Docs](https://pypi.org/project/watchdog/)

## License

This project is part of the Personal AI Employee Hackathon 0.

---

*Built with ❤️ for the AI Employee Hackathon 0 - January 2026*
