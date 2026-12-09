# AI Service

AI Service provides reusable AI capabilities for other applications. The included demos show how to integrate the API and Angular UI packages.

<p>
  <img src="docs/assets/screenshots/visual%20demo.jpg" alt="Visual demo with scripted messages, a JSON artifact, and the message composer" width="280">
  <img src="docs/assets/screenshots/live%20demo.jpg" alt="Live demo with a conversation, token usage, estimated cost, and the message composer" width="280">
</p>

## Features

- Run multi-turn conversations with streaming responses, MCP tools, and structured artifacts. [Conversations](docs/domains/conversations.md)
- Embed an Angular chat component with optional session handling and composer dictation. [Chat UI](frontend/projects/chat-ui/README.md)
- Generate and download PNG images through the API or reusable Angular UI. [Image generation](docs/domains/image-generation.md)
- Transcribe raw audio independently of a conversation. [Speech-to-text](docs/domains/transcriptions.md)
- Generate vectors using a stable embedding profile for your application's storage and search. [Embeddings](docs/domains/embeddings.md)

## Documentation

Start the conversation and image generation visual demos without model credentials. [Local setup](docs/development/general.md#run-locally)

Find development, integration, and deployment guides in the [documentation index](docs/README.md).
