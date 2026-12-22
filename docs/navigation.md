# Repository navigation

## System overview

```mermaid
flowchart LR
    Browser --> Gateway[NGINX gateway]
    Gateway -->|pages| Demos[Angular demo app]
    Gateway -->|HTTP and SSE| API[FastAPI]
    Demos --> Packages[Chat UI and image generation packages]
    Consumer[Consuming application] --> Packages
    Consumer -->|HTTP and SSE| API
    API --> OpenAI
    API -->|MCP tools and resources| Kochwiki[External Kochwiki backend]
    Kochwiki -->|embedding requests| API
```

The gateway serves the demos and proxies the API. Angular packages can render host-supplied state or use their controllers to connect to the API. The [local setup guide](development/general.md#run-locally) lists demo modes and their prerequisites.

## Code map

| Area | Start here |
| --- | --- |
| Backend | FastAPI [assembly](../backend/app/main.py) and [capability lifecycle](../backend/app/lifespan.py). |
| Conversations | [Session routes](../backend/app/capabilities/conversations/http.py), [background runner](../backend/app/capabilities/conversations/runner.py), and [Kochwiki agent wiring](../backend/app/capabilities/conversations/wiring.py). |
| Independent capabilities | Routes and provider adapters for [embeddings](../backend/app/capabilities/embeddings/), [speech-to-text](../backend/app/capabilities/transcriptions/), and [image generation](../backend/app/capabilities/image_generation/). |
| Frontend | [Demo routes](../frontend/src/app/app.routes.ts), the [Chat UI package](../frontend/projects/chat-ui/), and the [image generation package](../frontend/projects/image-generation/). |
| Deployment | [Compose definitions and gateway routing](../deployments/). See [Operation](operation.md) for deployment and releases. |

## Follow a flow

A conversation submission goes from the [session controller](../frontend/projects/chat-ui/conversation/src/session-controller.ts) through the session API to the runner. The runner executes the turn in the background. The API streams snapshots over SSE, and the [presentation mapper](../frontend/projects/chat-ui/conversation/src/session-presentation.ts) turns those snapshots into UI state. See the [conversation contract](domains/conversations.md#observation-and-recovery) for recovery behavior.

## Find related tests

- Backend tests live in [backend/tests/](../backend/tests/). Frontend specs live alongside application and package code.
- Browser flows live in [frontend/e2e/](../frontend/e2e/). See [E2E prerequisites and commands](development/change-validation.md#end-to-end-browser-tests).
- Validation and deployment tests live in [.agents/validation/](../.agents/validation/) and [deployments/tests/](../deployments/tests/).
