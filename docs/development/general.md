# General development

See [Change Validation](change-validation.md) for formatting, linting, and test commands, and [Agentic Coding](agentic-coding.md) for AI-assisted workflows.

## Prerequisites

- Python 3.13 and Node.js 24 for host development; Docker with Compose v2 for containers.
- Commands below use PowerShell. Use `npm.cmd` if PowerShell blocks `npm.ps1`.
- Keep credentials in ignored `.env` files; tracked examples contain placeholders.

## Run locally

From **backend/**:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m uvicorn app.main:app --reload --port 8004
```

After changing backend dependencies, regenerate the pinned files from **backend/** with [uv](https://docs.astral.sh/uv/):

```powershell
uv pip compile pyproject.toml --universal --python-version 3.13 -o requirements.txt
uv pip compile pyproject.toml --universal --python-version 3.13 --extra test --extra dev --constraint requirements.txt -o requirements-dev.txt
```

Use `--upgrade` when intentionally updating existing pins, and review both generated files together.

In another terminal, from **frontend/**:

```powershell
npm ci
npm run start:app
```

Open `http://localhost:4200` to choose a demo. The conversation visual demo uses a scripted backend, and the image generation visual demo uses a predefined image with selectable failure scenarios. Both work without model credentials. Refresh or re-enter a conversation demo to start a new session.

For live demos, copy [backend/.env.example](../../backend/.env.example) to `backend/.env`, set the [required provider, model, and storage settings](../operation.md#configuration) for the demo, and restart the backend. The live demos share the unverified `demo:default` identity across browsers. The frontend proxies API requests to port 8004. Interactive API documentation is at `http://localhost:8004/api/docs`.

### Container alternative

Start Certificate Gateway locally as a separate Compose project. Copy [deployments/.env.example](../../deployments/.env.example) to `deployments/.env`. From the **repository root**:

```powershell
docker compose --env-file deployments/.env -f deployments/docker-compose-common.yml -f deployments/docker-compose-local.yml up --build
```

Open `https://ai-service.home.arpa:4433` or the AI Service URL configured in Caddy. Rebuild after backend changes. Follow backend logs with the same Compose command prefix and `logs -f backend`.

#### Frontend live reload through the gateway

With the local stack running on Docker Desktop, start Angular from **frontend/** and leave it running:

```powershell
npm run start:app -- --host 127.0.0.1
```

Set `AI_SERVICE_FRONTEND_DEV_SERVER=1` in `deployments/.env` and recreate the AI Service gateway from the **repository root**:

```powershell
docker compose --env-file deployments/.env -f deployments/docker-compose-common.yml -f deployments/docker-compose-local.yml up -d --no-deps --force-recreate gateway
```

Open `https://ai-service.home.arpa:4433` in your local gateway Chrome window. The AI Service gateway forwards the frontend and live-reload WebSocket to Angular on port `4200` and continues to handle `/api`. For a custom hostname, add it to the development `serve` configuration's `allowedHosts` in [frontend/angular.json](../../frontend/angular.json). To switch back to the built frontend, set `AI_SERVICE_FRONTEND_DEV_SERVER=0` and rerun the gateway command.

## Frontend scripts

Run `npm run <script>` from **frontend/** after `npm ci`. Common scripts in [package.json](../../frontend/package.json) include:

- `start:app`, `build:app`, and `watch:app` run or build the app. See [chat UI development](#develop-the-chat-ui-package) and [image generation development](#develop-the-image-generation-package) for library commands.
- `test:app` and `test:image-generation` run focused test groups. Browser tests require Playwright Chromium.
- `ng` forwards arguments to the Angular CLI.

## Update generated contracts

Install backend and frontend dependencies first. From **frontend/**:

```powershell
$env:PYTHON = (Resolve-Path ../backend/.venv/Scripts/python.exe).Path
npm run generate:conversation-contract
npm run check:conversation-contract
npm run generate:transcription-contract
npm run check:transcription-contract
npm run generate:image-generation-contract
npm run check:image-generation-contract
```

Generators produce TypeScript types and Zod validators from backend schemas without starting the application. Manual commands use `PYTHON` when set or Python on PATH; automated validation selects the repository virtual environment explicitly. Check commands compare generated output without modifying checked-in files. Ship backend schema changes, generated files, and frontend consumers together. Review generated changes; do not edit them by hand.

## Develop the chat UI package

From **frontend/**, run `npm run build:chat-ui`, then `npm run watch:chat-ui`. In the sibling **kochwiki-v2/frontend/** checkout, run `npm run link:chat-ui` and `npm start`. Reinstalling Kochwiki dependencies replaces the local link; link again when needed. CI and Docker use the published package.

See the [package README](../../frontend/projects/chat-ui/README.md) for component integration, themes, and renderers.

### Package and browser checks

From **frontend/**, run `npm run build:chat-ui`, then `node scripts/check-chat-ui-package.mjs`. This verifies built exports, runtime behavior, explicit application identity, and strict consumer declarations without workspace aliases.

For manual layout and interaction checks, use [Conversation Visual Demo](http://localhost:4200/demos/conversation/visual) with the [local servers](#run-locally) running. Check narrow viewports, scrolling, artifact expansion, and keyboard submission in Chrome and Firefox. Refresh to restart the scripted session.

## Develop the image generation package

After `npm ci`, build the standalone image generation package from **frontend/** with `npm run build:image-generation`, then verify its packed controller entrypoint and declarations with `npm run check:image-generation-package`. Use `npm run pack:image-generation` to build and create a package archive.

Run its tests from **frontend/** with `npm run test:image-generation` after completing [local setup](#run-locally). For a specific spec, run `npm run build:image-generation` followed by `npx ng test image-generation --watch=false --include '<spec-path>'`.

## Evaluate conversation tool use

Complete [local setup](#run-locally), including the editable backend Python 3.13 environment with `test` and `dev` extras, and configure the [conversation Live Demo provider key and model](../operation.md#configuration) in the environment or `backend/.env`. From the **repository root**, run:

```powershell
ai-setup-validate --groups ai-evals
```

Each invocation runs the single case afresh against the real model, making paid requests, and writes its report and execution log to a unique directory under `.codex-validation/evals/manual/`. The console shows the report location and available result, model, reasoning, and tool-call evidence. The command fails if the evaluation fails or required credentials are missing.

Standard validation and hooks exclude evaluations. The runner requires explicit group selection; use `--groups ai-evals:conversation` to select this evaluation specifically. The standalone module also accepts a caller-selected `--report` path.

CI runs this evaluation as a blocking publication gate using the Live Demo configuration. Missing credentials, including on fork pull requests, fail the gate. When the evaluation step fails, download `evals-diagnostics` for available reports and logs; artifacts are retained for seven days. A setup failure may prevent report creation. The single explicit greeting attempt does not establish general tool-selection reliability and provider outages can block publication. See the [case and evaluator](../../backend/app/evals/conversation_tool_use.py) and [Pydantic Evals documentation](https://ai.pydantic.dev/evals/).
