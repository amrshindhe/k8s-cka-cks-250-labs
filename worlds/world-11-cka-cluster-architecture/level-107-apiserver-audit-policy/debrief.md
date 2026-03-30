## Level 107: Audit Policy Levels

Audit levels (in order of verbosity):
- **None**: No logging
- **Metadata**: Log request metadata only (no body)
- **Request**: Log metadata + request body
- **RequestResponse**: Log metadata + request + response body

For secrets, use `RequestResponse` to capture who accessed what data and when.