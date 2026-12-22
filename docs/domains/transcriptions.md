# Speech-to-text

`POST /api/v1/transcriptions` transcribes one raw audio recording without a session or identity header. Send the encoded bytes with their actual `Content-Type`, including any codec parameters. With the [local backend](../development/general.md#run-locally) running and `recording.webm` in the current directory, run this from PowerShell.

```powershell
curl.exe -X POST http://localhost:8004/api/v1/transcriptions -H 'Content-Type: audio/webm;codecs=opus' --data-binary '@recording.webm'
```

See `/api/docs` on the running service for supported media types and response schemas. A successful response preserves the provider's text, including whitespace or an empty string. The provider detects the language, and the server selects the [configured model](../operation.md#configuration).

Send a nonempty body of at most 25,000,000 bytes. The browser recorder's five-minute cap can still produce larger files depending on encoding. The provider validates the encoded audio. `422 invalid_audio` covers an empty body or audio the provider identifies as invalid. `503 transcription_unavailable` covers missing configuration, provider rate limits, and provider HTTP 503 responses.

The backend sends audio to OpenAI with a 120-second deadline for transcription and no automatic retries. It holds audio in per-request memory and discards audio and transcripts after the request. Detected disconnection cancels local work. Provider processing and charges can continue. See [OpenAI's data controls](https://developers.openai.com/api/docs/guides/your-data#storage-requirements-and-retention-controls-per-endpoint) for provider retention and training policy.

## Proxy limits

The gateway disables request buffering for this route, allows 60 seconds between incoming reads, and uses 150-second upstream send and read inactivity timeouts. Configure additional proxies to allow the upload size and accommodate these limits. [Gateway configuration](../../deployments/gateway/nginx.conf)
