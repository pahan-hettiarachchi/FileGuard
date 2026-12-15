# FileGuard — File Integrity Monitoring (FIM) Tool

A lightweight, Python-based File Integrity Monitoring (FIM) prototype that detects unauthorized or unexpected file changes inside a monitored directory using SHA-256 cryptographic hashing, SQLite baseline storage, and a real-time Streamlit security dashboard.

## Architecture Overview

```text
Watched Folder (watched/)
       │
       ▼  (Polls every 3 seconds)
Python Monitoring Engine (monitor.py)
       │  • Computes 64-character SHA-256 digests
       │  • Compares against saved baseline hashes
       ▼
SQLite Database (fileguard.db)
       │  • baseline table (latest observed file hashes)
       │  • alerts table (UTC-timestamped CREATED / MODIFIED / DELETED events)
       ▼
Streamlit Security Dashboard (dashboard.py)
          • Live metrics & activity bar chart
          • Event-type filtering & CSV alert export
