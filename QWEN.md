# Personal AI Employee Hackathon 0 - Project Context

## Project Overview

This repository contains the blueprint and resources for **Personal AI Employee Hackathon 0: Building Autonomous FTEs (Full-Time Equivalent) in 2026**. The project proposes a local-first, agent-driven architecture for building a "Digital FTE" — an AI agent that proactively manages personal and business affairs 24/7.

### Core Concept

A **Digital FTE** is an AI agent built and priced as if it were a human employee, offering:
- **24/7 availability** (168 hours/week vs human 40 hours/week)
- **85-90% cost savings** (cost per task: ~$0.50 vs ~$5.00)
- **Instant scaling** (exponential vs linear)
- **99%+ consistency** in task execution

### Architecture Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| **The Brain** | Claude Code | Primary reasoning engine |
| **The Memory/GUI** | Obsidian (Markdown) | Local knowledge base & dashboard |
| **The Senses** | Python Watchers | Monitor Gmail, WhatsApp, filesystems |
| **The Hands** | MCP Servers | Model Context Protocol for external actions |

### Key Patterns

1. **Watcher Pattern**: Lightweight Python scripts monitor inputs and create `.md` files in `/Needs_Action` folder
2. **Ralph Wiggum Loop**: A Stop hook pattern that keeps Claude iterating until tasks are complete
3. **Human-in-the-Loop (HITL)**: Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
4. **Business Handover**: Autonomous weekly audits generating "Monday Morning CEO Briefing"

## Directory Structure

```
Personal-AI-Employee-FTE-Hacakathon-0/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main blueprint document
├── QWEN.md                         # This context file
├── skills-lock.json                # Qwen skill dependencies
├── .qwen/
│   └── skills/
│       └── browsing-with-playwright/  # Playwright automation skill
└── .gitattributes                  # Git text normalization
```

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian vault, 1 Watcher, Claude integration, basic folder structure |
| **Silver** | 20-30 hrs | Multiple Watchers, LinkedIn posting, Plan.md generation, 1 MCP server, HITL workflow |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, social media (FB/IG/Twitter), CEO Briefing, Ralph Wiggum loop |
| **Platinum** | 60+ hrs | Cloud deployment, Work-Zone specialization, A2A upgrades, production-ready |

## Key Files

### `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
The comprehensive architectural blueprint containing:
- Prerequisites and setup instructions
- Architecture diagrams and component descriptions
- Watcher implementation templates (Gmail, WhatsApp, Filesystem)
- MCP server configuration examples
- Business Handover templates
- Ralph Wiggum loop implementation guide
- CEO Briefing generation logic

### `skills-lock.json`
Tracks Qwen skill dependencies. Currently includes:
- `browsing-with-playwright`: Browser automation capability for web-based watchers

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base |
| Python | 3.13+ | Watcher scripts |
| Node.js | v24+ LTS | MCP servers |
| GitHub Desktop | Latest | Version control |

### Setup Steps

1. **Install required software** (see Prerequisites above)
2. **Create Obsidian vault** named `AI_Employee_Vault` with folders:
   - `/Inbox` - Raw incoming items
   - `/Needs_Action` - Items requiring processing
   - `/In_Progress/<agent>/` - Claimed items
   - `/Pending_Approval` - Awaiting human approval
   - `/Approved` - Approved actions
   - `/Done` - Completed tasks
   - `/Plans` - Generated plans
   - `/Briefings` - CEO briefings
   - `/Accounting` - Transaction logs
3. **Verify Claude Code**: `claude --version`
4. **Set up UV Python project** for watcher scripts
5. **Configure MCP servers** in `~/.config/claude-code/mcp.json`

### Example Commands

```bash
# Start a Ralph Wiggum loop for autonomous task processing
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10

# Run a watcher script (example)
python watchers/gmail_watcher.py --vault-path /path/to/vault

# Schedule daily briefing (cron example)
0 8 * * * claude "Generate Monday Morning CEO Briefing"
```

## Development Conventions

### Folder Structure for AI Employee Vault

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time summary
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1/Q2 objectives
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items awaiting processing
├── In_Progress/              # Currently being worked on
│   └── <agent_name>/
├── Pending_Approval/         # Awaiting human decision
├── Approved/                 # Approved for execution
├── Rejected/                 # Rejected items
├── Done/                     # Completed tasks
├── Plans/                    # Generated action plans
├── Briefings/                # CEO briefings
├── Accounting/
│   └── Current_Month.md      # Transaction log
└── Updates/                  # Cloud-to-local sync (Platinum)
```

### Markdown Schema Conventions

All action files use YAML frontmatter:

```yaml
---
type: email|whatsapp|payment|task
from: sender@example.com
subject: Subject line
received: 2026-01-07T10:30:00Z
priority: high|medium|low
status: pending|in_progress|completed
---
```

### Approval Request Schema

```yaml
---
type: approval_request
action: payment|send|post
amount: 500.00
recipient: Client Name
created: 2026-01-07T10:30:00Z
expires: 2026-01-08T10:30:00Z
status: pending
---
```

## Testing Practices

1. **Watcher Testing**: Verify each watcher creates correctly formatted `.md` files
2. **MCP Integration**: Test each MCP server action in isolation before automation
3. **HITL Workflow**: Validate approval/rejection file movement triggers correct actions
4. **Ralph Wiggum Loop**: Ensure loop terminates on task completion or max iterations

## Contribution Guidelines

- All AI functionality should be implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- Document new Watcher implementations with the base pattern from the main blueprint
- Keep secrets separate: `.env`, tokens, WhatsApp sessions never sync in vault
- Follow the single-writer rule for `Dashboard.md` (Local only)
- Use claim-by-move rule for multi-agent coordination

## Resources

- **Zoom Meeting**: Wednesdays 10:00 PM PKT
  - Meeting ID: 871 8870 7642
  - Passcode: 744832
- **YouTube**: [Panaversity Channel](https://www.youtube.com/@panaversity)
- **Ralph Wiggum Reference**: [claude-code/.claude/plugins/ralph-wiggum](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- **MCP Servers**: [Model Context Protocol](https://github.com/modelcontextprotocol)
