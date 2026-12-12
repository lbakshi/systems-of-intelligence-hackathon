# Systems of Intelligence Hackathon

A starter repository for teams participating in the [Systems of Intelligence hackathon](https://mntnview-hack.durableintel.com/). Use this template to give your team a shared workspace for collaboration, code, infrastructure, and project documentation.

Select **Use this template** on GitHub to create your team's repository, then invite your teammates as collaborators. GitHub repository access is separate from the Azure access configured below.

## Banjo NEV dashboard (private, read-only)

A live view of how Banjo Aeronautics is doing in Space Race: NEV, rank, revenue, each station's health,
markets, what changed tick by tick, rivals' moves, and advice on what to do next. It also records stable
periods as patterns and opens an incident with causes, quick actions and prevention when revenue drops.

It only reads free endpoints and never sends orders, so any teammate can run their own copy at the same time.
It binds to `127.0.0.1`, so only your own machine can open it.

**Start it** (needs [uv](https://docs.astral.sh/uv/) and Python 3.11+):

```bash
git clone https://github.com/lbakshi/systems-of-intelligence-hackathon.git && cd systems-of-intelligence-hackathon
cp .env.example .env                # then set SPACERACE_API_URL and SPACERACE_API_TOKEN (get the sr-... token from Lakshya)
uv run python -m dashboard 8090 2   # port 8090, poll every 2 seconds
```

Open **http://127.0.0.1:8090** and leave the terminal open (Ctrl+C stops it).

| Command | What it does |
|---|---|
| `uv run python -m dashboard 8091 3` | Another port and poll interval, if 8090 is taken ("address already in use") |
| `uv run python -m dashboard.report` | Text summary in the terminal, for you or an agent. Reads the running dashboard, or polls once if none is running |
| `uv run --group dev pytest -q tests/test_advisor.py` | Advisor tests |

- History is saved in `data/*.jsonl` (gitignored), so a restart picks up where it left off.
- After pulling advisor changes, restart the dashboard. A running copy keeps the old rules.
- Never add `/v1/company/telemetry` or `/state` calls to it: they charge DSN fees to the whole team.
- Claude Code users: the `nev-dashboard` skill (`.claude/skills/nev-dashboard/`) runs and reads it for you,
  and its `LESSONS.md` records what the advisor has learned.

## Running tools in Azure (team infrastructure)

All always-on services run as containers in Azure Container Apps (`hack-rg`, environment `banjo-env`) and are defined
in this repo under `infra/`. To bring your own tool in, copy `infra/apps/_example` to `infra/apps/<tool>`, edit its
`app.json` and `Dockerfile`, and run `infra/deploy-app.sh <tool>` once. After that, pushes to `main` redeploy it
automatically. Full steps and the stability rules: the "Bring your tool into the IaC" section of `AGENTS.md`.

## Table of contents

Follow these procedures in order. The original Azure trial owner completes Procedures 1 and 2; team members then use their assigned Entra accounts for Procedures 3 and 4.

| Procedure | What it covers |
|---|---|
| [1. Sign up for a free Azure account](<Proc1 - Free Azure Trial.md>) | Create the team's Azure trial and record its subscription and tenant IDs. |
| [2. Create team accounts and assign group access](<Proc2 - Invite Teammates.md>) | Run the Bash or PowerShell setup script to register subscription resource providers and create five Entra users, the Azure Admin group, `hack-rg`, and its Owner and SandboxGroup Data Owner assignments. Includes a manual alternative. |
| [3. Recommended Azure services](<Proc3 - Recommended Azure Services.md>) | Choose services, configure service-specific data access, and assign managed-identity permissions. |
| [4. Set up MCP servers for AI agents](<Proc4 - Recommended MCP Server Setup.md>) | Connect Microsoft Learn and Azure MCP servers in supported clients. |

## Included tooling

Run **one** of the equivalent team setup scripts locally or in the optional dev container. Procedure 2 lists the local prerequisites: PowerShell 7.3+ and Azure CLI, or Bash 4+, Azure CLI, `jq`, and `openssl`. On Windows, the Git Bash entry point uses PowerShell for Windows-safe credential storage.

The `.devcontainer\devcontainer.json` configuration provides an optional Linux environment with Azure CLI, Bicep, PowerShell, **Docker-in-Docker**, and an **SSH server** for `gh codespace ssh`. Teams can build and run container images inside the dev container using its own Docker daemon, without sharing the host's Docker socket. Follow Procedure 2 to open it locally or in GitHub Codespaces. Existing containers must be rebuilt to pick up the Docker and SSH features.

Docker-in-Docker requires a **privileged** dev container; use it only on a host that permits this. Local dev containers still require a host container runtime such as Docker Desktop; Codespaces supplies that runtime. See Procedure 3 for building `linux/amd64` images and pushing them to Azure Container Registry when free-trial ACR Tasks are unavailable.

- **Bash:** `scripts\bootstrap-team.sh`
- **PowerShell:** `scripts\bootstrap-team.ps1`

The original trial owner runs the setup script for the team and can rerun the same command to complete missing setup; **no reuse flag is needed**. Each resource is checked before creation: existing valid resources are skipped, and only missing setup is created. Existing users and passwords are preserved, and credential files are written only for new users. Both versions use `scripts\resource-providers.json` to request registration of the required subscription providers, including AKS and its managed-identity, monitoring, and policy support. They skip providers already registered or registering and submit missing registrations **without waiting**. Confirm required providers show **Registered** before deploying services. Participants should not each rerun the script. Node.js/npm and MCP clients are not included; use an IT-approved environment for the MCP setup in Procedure 4.

## Collaborate safely

Keep application code, infrastructure definitions, and shared instructions in your team's repository. Never commit passwords, tokens, Azure credentials, database data, or container image exports. The setup scripts save initial credentials outside the workspace; import them into an approved password manager and distribute only each participant's own credentials. For container runs, import credentials before rebuilding the container.

The `.gitignore` excludes common local state and sensitive files, but it does not replace reviewing changes before committing. After the event, follow the cleanup guidance in Procedures 2 and 3 to remove Azure resources and temporary team identities.
