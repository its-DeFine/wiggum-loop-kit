# Wiggum Loop Kit

Open-source MVP for the "prompt -> generate -> run -> fix -> repeat" workflow.

This project provides:

- `wiggum-loop create`: scaffold a weekend-ready FastAPI app from plain-English specs.
- `wiggum-loop plan`: preview which features the spec implies.
- `wiggum-loop loop`: run a deterministic generate/test/fix loop with retries.
- `wiggum-loop init-loop`: create a reusable TOML loop config file.

## Why

The goal is to remove boilerplate so you can focus on product behavior:

- App skeleton with tests, CI, Dockerfile, Makefile, and deploy script.
- Feature inference from text (`auth`, `billing`, `database`, `jobs`).
- Quality loop automation for local command-based iteration.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

## Usage

### 1) Plan features from a plain-English spec

```bash
wiggum-loop plan --spec "Build a SaaS API with auth, Stripe billing, Postgres, and background jobs"
```

### 2) Scaffold a new app

```bash
wiggum-loop create \
  --name "Founder CRM" \
  --spec "FastAPI service with auth, billing, and postgres" \
  --out-dir ./output
```

This creates `./output/founder-crm` with:

- `app/` FastAPI code
- `tests/` pytest suite
- `.github/workflows/ci.yml`
- `Dockerfile`, `Makefile`, `scripts/deploy.sh`

### 3) Run the loop

```bash
wiggum-loop loop \
  --generate "make lint || true" \
  --test "make test" \
  --fix "ruff check . --fix && ruff format ." \
  --max-iterations 3 \
  --cwd ./output/founder-crm
```

### 4) Reuse loop settings from TOML

```bash
wiggum-loop init-loop --path ./output/founder-crm/.wiggum-loop.toml
wiggum-loop loop --config ./output/founder-crm/.wiggum-loop.toml
```

## Loop Config Format

```toml
[loop]
generate = "python -m pip install -e .[dev]"
test = "pytest -q"
fix = "ruff check . --fix && ruff format ."
max_iterations = 4
cwd = "."
```

## Development

```bash
make lint
make test
make verify
```

## License

MIT
