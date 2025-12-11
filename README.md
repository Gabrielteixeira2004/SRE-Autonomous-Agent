# Groq-Todo SRE Manager

A simulation of an SRE (Site Reliability Engineering) Manager agent that autonomously fixes system incidents using a "Router Pattern".

## Overview

This project demonstrates a hierarchical agent architecture where:
1.  **Main Agent (SRE Manager)**: Manages the high-level plan and delegates tasks.
2.  **Tools Engine (Router)**: Executes specific technical tools (SQL, Logs, Metrics) via a sub-agent.

## Installation

This project is managed with [`uv`](https://github.com/astral-sh/uv).

1.  **Install dependencies**:
    ```bash
    uv sync
    ```

2.  **Set up environment variables**:
    Ensure you have your `.env` file configured with the necessary API keys (e.g., `GROQ_API_KEY`).
    The project expects the `.env` file at `C:/Users/GabrielLuizGomesTeix/OneDrive/env/.env` (configurable in `utils.py`).

## Usage

Run the simulation:

```bash
uv run main.py
```

## Simulation Scenario

The agent is presented with a scenario:
> "DB-Shard-04 is down (99% CPU). Fix it and write a post-mortem."

It will:
1.  Analyze resources (Metrics).
2.  Check application logs.
3.  Identify the root cause (Lock/Process ID).
4.  Fix the issue (SQL/Kill command).
5.  Generate a post-mortem report (`incident_post_mortem.md`).
