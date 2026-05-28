# ⚙️ AutoFlow — Visual Automation Engine

Python-based automation pipeline engine. Define multi-step workflows in YAML,
execute them locally or on a schedule. Think n8n, but scriptable and self-hosted.

## Features
- YAML-defined pipelines with typed nodes
- Built-in nodes: HTTP request, file read/write, transform, filter, email, Slack
- Conditional branching and error handling
- CLI runner + optional scheduler

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env
```

## Usage
```bash
# Run a pipeline once
python run.py --pipeline pipelines/fetch_and_notify.yaml

# Run on a schedule
python run.py --pipeline pipelines/daily_report.yaml --cron "0 9 * * *"

# List available nodes
python run.py --list-nodes
```

## Pipeline Format
```yaml
name: Fetch & Notify
steps:
  - name: Fetch Data
    node: http_request
    config:
      url: https://api.example.com/data
      method: GET
  - name: Filter Results
    node: filter
    config:
      field: status
      value: active
  - name: Notify Slack
    node: slack
    config:
      channel: "#alerts"
      message: "Found {count} active items"
```

## Built-in Nodes
| Node | Description |
|------|-------------|
| `http_request` | Make HTTP GET/POST requests |
| `file_read` | Read CSV, JSON, or text files |
| `file_write` | Write output to file |
| `filter` | Filter list data by field/value |
| `transform` | Apply Python expression to data |
| `slack` | Send Slack message |
| `email` | Send email via SMTP |

## Part of
[Cybersecurity + Automation + AI 5-Month Roadmap](https://github.com/malikatemz) — Month 3
