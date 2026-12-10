# Contributing to PrismForge

Thanks for helping make clear, accurate, visually engaging explanations easier to create. Small focused improvements, examples, documentation corrections and tests are welcome.

## Development setup

Requirements: Python 3.11+, Git and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/bhedanikhilkumar-code/prismforge-visual-skill.git
cd prismforge-visual-skill
cd mcp_server
uv sync --dev
uv run pytest
uv run prismforge-mcp
```

The last command starts the MCP stdio server and waits for an MCP client. Stop it with Ctrl+C. Tests do not require an API key or call a paid image service.

## What to improve

- Keep the skill provider-neutral. It should work with an agent's built-in image tool and must not require MCP.
- Treat visual polish as support for understanding: one clear focal point, deliberate contrast, readable labels and a restrained semantic palette.
- Preserve technical truth. Never invent mechanisms, equations, dimensions, anatomy or source facts to improve composition. Flag unclear or conflicting source material rather than guessing.
- Generated text can be inaccurate. Prefer short labels, then have the agent check them; for dense text, advise adding labels with a trusted layout/editor step instead of trusting image rendering.
- Keep output useful across subjects, languages, orientations, accessibility needs and beginner/expert audiences.
- For MCP changes, avoid logging prompts, source documents, image bytes or credentials. Read secrets only from environment variables, validate filenames and bound downloads.
- Keep examples and setup instructions current. Do not claim a model, account, image quality or feature is guaranteed unless the implementation can verify it.

## Making a change

1. Open an issue or describe the problem and intended user benefit in your pull request.
2. Make one focused change. Preserve unrelated behavior and keep the skill instructions readable for non-developers.
3. Add or update tests for code changes. For documentation-only changes, verify links, commands, JSON and file paths.
4. Run `cd mcp_server && uv run pytest` and `uv run python -m compileall prismforge_mcp tests`.
5. Summarize what changed, how it was tested, and any limitations. Do not include API keys or private source images.

## Pull requests

- Use a clear title and explain the user impact.
- Link related issues where applicable.
- Include before/after examples when changing prompt behavior.
- Keep generated images and large binary artifacts out of source control unless they are specifically needed, licensed, and documented.
- Do not bump a release tag in a feature pull request. Releases are versioned and packaged by the maintainers.

By contributing, you agree that your contribution is provided under the repository's MIT license.
