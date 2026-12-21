# Operation

## Deployment layout

| Environment | Compose file | Image channel |
| --- | --- | --- |
| Local | [docker-compose-local.yml](../deployment/docker-compose-local.yml) | Built from source |
| Staging | [docker-compose-staging.yml](../deployment/docker-compose-staging.yml) | `alpha` |
| Production | [docker-compose-production.yml](../deployment/docker-compose-production.yml) | `latest` |

Keep [docker-compose-common.yml](../deployment/docker-compose-common.yml) and the [gateway directory](../deployment/gateway/) alongside the environment's Compose file. Pass the common file first and the environment file second using `-f`.

Start Certificate Gateway separately in every environment for browser-facing HTTPS. Only the AI Service Nginx gateway joins the shared gateway network. Both Caddy and KochWiki reach it as `ai-service-gateway`. The Nginx gateway publishes no host port. Use the same `CERTIFICATE_GATEWAY_NETWORK` across deployments in an environment.

The Nginx gateway uses port 80 on both networks. The shared address serves the frontend and API. When `KOCHWIKI_MCP_URL` is set, the startup script adds the outbound MCP relay on the private address, `ai-service-private-gateway`.

## Configuration

Create `deployment/.env` from [.env.example](../deployment/.env.example); host-side development uses `backend/.env`. Process environment values override backend file settings.

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Provider credentials for transcription, embeddings, image generation, Kochwiki, and Live Demo. |
| `TRANSCRIPTION_OPENAI_MODEL` | Optional transcription model; defaults to `gpt-transcribe`. |
| `IMAGE_GENERATION_OPENAI_MODEL` | Optional GPT Image model for image generation; blank disables it. |
| `IMAGE_GENERATION_STORAGE_ROOT` | Absolute dedicated image storage directory; blank leaves storage unconfigured. |
| `KOCHWIKI_OPENAI_MODEL` | Model used by the Kochwiki agent. |
| `KOCHWIKI_MCP_URL` | Streamable HTTP MCP endpoint. The example uses `http://kochwiki-mcp-http/mcp/`. The backend calls a private listener on the AI Service gateway, which forwards to this endpoint. Leave it empty to disable KochWiki MCP. |
| `KOCHWIKI_OPENAI_REASONING_EFFORT` | Optional model reasoning effort; blank uses the model default. Support depends on the selected model. |
| `LIVE_DEMO_OPENAI_MODEL` | Model used by the conversation Live Demo. |
| `LIVE_DEMO_OPENAI_REASONING_EFFORT` | Optional model reasoning effort; blank uses the model default. Support depends on the selected model. |

Visual Demo (`visual-demo`) needs no provider or Kochwiki settings. Live Demo (`live-demo`) requires `OPENAI_API_KEY` and `LIVE_DEMO_OPENAI_MODEL`; Kochwiki also requires its model and MCP URL. Missing required settings or initialization failure leaves the affected agent unavailable with `503 agent_unavailable`; restart after correcting startup configuration. Kochwiki connects MCP per turn, so an outage can recover on a later turn without restarting.

The conversation Live Demo runs its greetings MCP server in the backend process. Direct MCP clients can reach `http://localhost:8004/mcp/` when running the backend locally. The gateway exposes only the API and frontend routes.

Transcription uses `OPENAI_API_KEY` and its own optional model setting. Missing credentials or an empty model make transcription unavailable without disabling other capabilities. See the [speech-to-text contract](domains/transcriptions.md) for upload limits, errors, and provider handling.

Image generation requires `OPENAI_API_KEY` and both image settings. It is disabled by default; admission returns `503 image_generation_unavailable` while other capabilities remain available. A configured storage root is initialized even if the provider is disabled; an unsafe or unusable root prevents startup. Host development needs an absolute, dedicated writable host directory. For Compose, set `IMAGE_GENERATION_STORAGE_ROOT=/var/lib/ai-service/image-generation` exactly; paths outside that mount are unsupported. Local Compose uses a named disk-backed volume. Staging and production bind `./backend/image-generation` relative to their Compose file: use separate deployment directories and roots for each environment, create each host folder, and grant the container write permission.

Run one backend replica and one worker with exclusive ownership of its disk-backed root. Never overlap instances sharing a root, including different Compose projects or manual processes; Compose cannot enforce that cross-project rule. Files and metadata grow without a quota until restart, and concurrent submissions have no application queue or spending limit. See [image generation](domains/image-generation.md) for retention and request behavior.

Account for unverified caller identity assertions when exposing the [conversation API](domains/conversations.md#session-rules) and [image generation API](domains/image-generation.md) through Caddy.

## Deploy or update

From **deployment/**, for production; substitute the staging filename as needed:

```powershell
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml pull
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml stop backend
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml ps -a backend
# Verify the old backend is stopped before continuing.
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml up -d --scale backend=1
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml restart gateway
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml ps -a
docker compose --env-file .env -f docker-compose-common.yml -f docker-compose-production.yml logs --tail=100 backend gateway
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

The [gateway](../deployment/gateway/nginx.conf) has a 60-second read inactivity timeout for conversation routes and no upstream retries. Conversation SSE sends heartbeats every 15 seconds. Set longer read inactivity timeouts on additional proxies and forward streams without buffering. See the [speech-to-text proxy limits](domains/transcriptions.md#proxy-limits) for audio uploads.
