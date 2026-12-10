# Security policy

Please report security issues privately to the repository owner through GitHub's **Report a vulnerability** feature. Do not open public issues containing credentials, private prompts, private source files or exploitable details.

The MCP server runs locally over stdio. It reads the optional image-service key from `PRISMFORGE_IMAGE_API_KEY`; it never asks the agent to send that secret as a tool argument. Keep keys outside version control, use a service endpoint you trust, and review generated output before sharing it. The optional renderer sends the prompt to the configured image service, so do not include confidential source material unless you are allowed to share it with that service.
