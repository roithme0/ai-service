# Operation

## Deployment layout

| Environment | Compose overlay | Image channel | Shared network default |
| --- | --- | --- | --- |
| Local | [docker-compose-local.yml](../deployments/docker-compose-local.yml) | Built from source | `certificate-gateway-local` |
| Staging | [docker-compose-staging.yml](../deployments/docker-compose-staging.yml) | `alpha` | `certificate-gateway-staging` |
| Production | [docker-compose-production.yml](../deployments/docker-compose-production.yml) | `latest` | `certificate-gateway-production` |

For local development, pass [docker-compose-common.yml](../deployments/docker-compose-common.yml) first and the local overlay second with `-f`. Staging and production hosts each use a single generated `compose.rollout.yml`.

Start the matching Certificate Gateway environment before AI Service on the same Docker engine. Certificate Gateway creates the shared network and serves browser-facing HTTPS. Only the AI Service Nginx gateway joins the shared gateway network. Both Caddy and KochWiki reach it as `ai-service-gateway`. The Nginx gateway publishes no host port. If you set `CERTIFICATE_GATEWAY_NETWORK`, use the same value in Certificate Gateway and its consumers in that environment.

The Nginx gateway uses port 80 on both networks. The shared address serves the frontend and API. When `KOCHWIKI_MCP_URL` is set, the startup script adds the outbound MCP relay on the private address, `ai-service-private-gateway`.

## Configuration

Create `deployments/.env` from [.env.example](../deployments/.env.example); host-side development uses `backend/.env`. Process environment values override backend file settings.

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Provider credentials for transcription, embeddings, image generation, research, Kochwiki, and Live Demo. |
| `RESEARCH_OPENAI_MODEL` | OpenAI Responses model supporting hosted web search with source extraction and strict structured output. |
| `TRANSCRIPTION_OPENAI_MODEL` | Optional transcription model; defaults to `gpt-transcribe`. |
| `IMAGE_GENERATION_OPENAI_MODEL` | Optional GPT Image model for image generation; blank disables it. |
| `IMAGE_GENERATION_STORAGE_ROOT` | Absolute dedicated image storage directory; blank leaves storage unconfigured. |
| `KOCHWIKI_OPENAI_MODEL` | Model used by the Kochwiki agent. |
| `KOCHWIKI_MCP_URL` | Streamable HTTP MCP endpoint. The example uses `http://kochwiki-gateway/mcp/`. The backend calls a private listener on the AI Service gateway, which forwards to this endpoint. Leave it empty to disable KochWiki MCP. |
| `KOCHWIKI_OPENAI_REASONING_EFFORT` | Optional model reasoning effort; blank uses the model default. Support depends on the selected model. |
| `LIVE_DEMO_OPENAI_MODEL` | Model used by the conversation Live Demo. |
| `LIVE_DEMO_OPENAI_REASONING_EFFORT` | Optional model reasoning effort; blank uses the model default. Support depends on the selected model. |

Visual Demo (`visual-demo`) needs no provider or Kochwiki settings. Live Demo (`live-demo`) requires `OPENAI_API_KEY` and `LIVE_DEMO_OPENAI_MODEL`; Kochwiki also requires its model and MCP URL. Missing required settings or initialization failure leaves the affected agent unavailable with `503 agent_unavailable`; restart after correcting startup configuration. Kochwiki connects MCP per turn, so an outage can recover on a later turn without restarting.

The conversation Live Demo runs its greetings MCP server in the backend process. Direct MCP clients can reach `http://localhost:8004/mcp/` when running the backend locally. The gateway exposes only the API and frontend routes.

Transcription uses `OPENAI_API_KEY` and its own optional model setting. Missing credentials or an empty model make transcription unavailable without disabling other capabilities. See the [speech-to-text contract](domains/transcriptions.md) for upload limits, errors, and provider handling.

Service callers use `POST /api/v1/research` without caller credentials. Configure `RESEARCH_OPENAI_MODEL` and `OPENAI_API_KEY` in the AI Service backend environment. Kochwiki calls the endpoint through its private relay. For a host-side check, send the request to the configured AI Service origin, such as `http://localhost:8004`. The [interactive API reference](http://localhost:8004/api/docs) shows the request and response models.

Send JSON fields `instructions`, `input`, and `output_schema`. Supply a closed root object with all properties required. Research supports closed objects, typed arrays, primitives, nullable `anyOf` unions, string enums, and descriptions. The success response contains schema-valid `output` and `sources` with URLs observed in completed provider search metadata. The gateway admits bodies up to 128 KiB and has a 50-second proxy read deadline. The backend has a 45-second research deadline and requires a completed hosted search even when the answer is empty.

Image generation requires `OPENAI_API_KEY` and both image settings. It is disabled by default; admission returns `503 image_generation_unavailable` while other capabilities remain available. A configured storage root is initialized even if the provider is disabled; an unsafe or unusable root prevents startup. Host development needs an absolute, dedicated writable host directory. For Compose, set `IMAGE_GENERATION_STORAGE_ROOT=/var/lib/ai-service/image-generation` exactly; paths outside that mount are unsupported. All Compose environments bind `./backend/image-generation` relative to their Compose file: use separate deployment directories and roots for each environment, create each host folder, and grant the container write permission.

Run one backend replica and one worker with exclusive ownership of its disk-backed root. Never overlap instances sharing a root, including different Compose projects or manual processes; Compose cannot enforce that cross-project rule. Files and metadata grow without a quota until restart, and concurrent submissions have no application queue or spending limit. See [image generation](domains/image-generation.md) for retention and request behavior.

Account for unverified caller identity assertions when exposing the [conversation API](domains/conversations.md#session-rules) and [image generation API](domains/image-generation.md) through Caddy.

## Deploy or update

### Generate the Compose file

From the source checkout's **deployments/** directory, use a Compose version supporting all three `config` flags below. Run in a shell and source directory dotenv environment free of unintended `COMPOSE_PROJECT_NAME` overrides. Choose one command per target environment and transfer its output only after it succeeds.

```sh
# Staging
docker compose -f docker-compose-common.yml -f docker-compose-staging.yml config --no-interpolate --no-path-resolution --no-env-resolution > compose.staging.rollout.yml
# Production
docker compose -f docker-compose-common.yml -f docker-compose-production.yml config --no-interpolate --no-path-resolution --no-env-resolution > compose.production.rollout.yml
```

The generated files preserve host variable references, Compose dollar escapes, and relative paths. Staging uses project `ai-service-staging` and the `alpha` images. Production uses project `ai-service-production` and the `latest` images. To verify the render, compare `config --format json` for the two source layers and the generated file from the same directory with identical dummy env values.

### Apply the rollout on the host

Place the generated file as `compose.rollout.yml` at the root of the target environment's existing deployment directory. Keep these paths under that same directory.

- `.env` with the environment's existing settings and secrets
- `gateway/nginx.conf` and `gateway/configure-mcp-relay.sh` from the same source revision
- `backend/image-generation/` with the existing data and container write permissions

Before applying this configuration to an existing environment, stop its backend and move its existing `image-generation/` directory to `backend/image-generation/`, preserving its data and permissions.

Use distinct deployment directories for staging and production. Start the matching Certificate Gateway first. From the target host deployment directory, run the commands below with the same `.env` throughout and clear any unintended shell or dotenv overrides of the Compose project name. If validation or any other step fails, resolve it before continuing.

```sh
docker compose --env-file .env -f compose.rollout.yml config --quiet
docker compose --env-file .env -f compose.rollout.yml pull
docker compose --env-file .env -f compose.rollout.yml stop backend
docker compose --env-file .env -f compose.rollout.yml ps -a backend
# Verify the old backend is stopped before continuing.
docker compose --env-file .env -f compose.rollout.yml up -d --scale backend=1
docker compose --env-file .env -f compose.rollout.yml restart gateway
docker compose --env-file .env -f compose.rollout.yml ps -a
docker compose --env-file .env -f compose.rollout.yml logs --tail=100 backend gateway
```

This stop-before-start sequence causes downtime and loses active sessions, image references and idempotency keys. Restarting the AI service's Nginx gateway refreshes its cached upstream addresses after a container replacement. For rollback, set the backend and frontend `image` references in the deployment's Compose file to the recorded version tags or digests, then repeat the sequence. Do not start a replacement until every old process using its storage root has stopped.

Check the visual demo through the gateway by submitting messages and observing text, artifacts, and the intentional scripted failure. Test Kochwiki through a configured consumer if enabled. Container startup alone does not verify model or MCP connectivity.

### Releases

The [publishing workflow](../.github/workflows/publish-app.yml) publishes both Docker Hub images and `@roithme0/chat-ui` to GitHub Packages from one commit. It does not deploy to a host. The image-generation package can be built and packed locally but is not published by this workflow.

| Repository tag | Published version | Channel |
| --- | --- | --- |
| `v1.2.0` | `1.2.0` | `latest` |
| `v1.3.0-alpha.1` | `1.3.0-alpha.1` | `alpha` |

Tags allow three numeric version parts, optionally `-alpha` or `-alpha.N`, without leading zeroes. Each release needs a new version; source package versions remain unchanged. Both builds must succeed before publication, but registry failures can still leave a partial release. Verify the entire workflow succeeded.

Record version tags or digests before updating. Channel tags move; matching version tags or digests make rollback reproducible. Follow the [deployment sequence and rollback guidance](#deploy-or-update).

## Persistence and recovery

There is no database, persistent session volume, or conversation restore workflow. Sessions, history, and accepted artifacts live in one backend process and disappear on restart. Multiple workers or replicas do not share them.

Retain deployment configuration and protect backups of credentials. Application rollback can restore image versions but cannot restore conversations. Data changed through MCP belongs to the external service and its backup procedures.

## Troubleshooting

| Symptom | Start here |
| --- | --- |
| An agent returns 503 | Backend initialization logs and the [required configuration](#configuration). |
| A turn fails | Backend logs, model access, and MCP reachability from the backend. Interrupted external operations may already have taken effect. |
| Embedding generation fails | `OPENAI_API_KEY`, provider reachability, and embedding logs. |
| Session returns 404 | Agent configuration, owner header, fixed session expiry, or backend restart. See [session rules](domains/conversations.md#session-rules). |
| Conversation submission returns 409 `busy` | Wait for the active turn to finish. |
| Observation disconnects | Check gateway and upstream connectivity. See [conversation recovery behavior](domains/conversations.md#observation-and-recovery). |

The [gateway](../deployments/gateway/nginx.conf) has a 60-second read inactivity timeout for conversation routes and no upstream retries. Conversation SSE sends heartbeats every 15 seconds. Set longer read inactivity timeouts on additional proxies and forward streams without buffering. See the [speech-to-text proxy limits](domains/transcriptions.md#proxy-limits) for audio uploads.
