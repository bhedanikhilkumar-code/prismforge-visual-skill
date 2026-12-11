# PrismForge

Turn a topic, process or tricky idea into a vivid, high-contrast 3D visual—with a clear focal point, intentional colour coding and the important parts highlighted. PrismForge is an agent skill plus an optional local MCP server. It works with the image-generation tool your agent already has; the MCP server can also render through an optional OpenAI-compatible Images API.

> Built to make complex ideas easier to see—not to promise that a generated image is factually correct. Check technical diagrams and labels before using them.

## See the level — made with PrismForge

These are real outputs from this skill. High colour grade, clean colour coding, main-point highlights, photo-real materials — any topic, any logic.

| | |
|---|---|
| <img src="assets/examples/Ruby_Laser_3D.webp" alt="Ruby Laser — 3D cutaway" width="420"/> | <img src="assets/examples/Optical_Fibre_3D.webp" alt="Optical Fibre — total internal reflection" width="420"/> |
| **Ruby Laser** — energy levels + stimulated emission | **Optical Fibre** — light trapped in the core |
| <img src="assets/examples/H2_Fuel_Cell_3D.webp" alt="H2 Fuel Cell" width="420"/> | <img src="assets/examples/Lead_Acid_Battery_3D.webp" alt="Lead Acid Battery" width="420"/> |
| **H₂ Fuel Cell** — anode vs cathode flow | **Lead-Acid Battery** — plates + electrolyte |
| <img src="assets/examples/Melt_Spinning_3D.webp" alt="Melt Spinning" width="420"/> | <img src="assets/examples/Wind_Turbine_3D.webp" alt="Wind Turbine — electricity to grid" width="420"/> |
| **Melt Spinning** — process sequence | **Wind Turbine** — electricity output to grid |

Every image follows the same rules: one focal subject, colour = meaning, output drawn as neat physical infrastructure (no blob-cable, no sparkles), and photo-real materials — never cartoon / AI-plastic look.

### From image to explainer video (opt-in animation)

After an image is approved, the agent can turn it into a short explainer video **only when you say yes**: the object is viewed in 3D with a slow push-in onto each part, gentle sway and layered flow motion — with NO rotation of the image ever — and the explanation text names exactly the part in view, one at a time, and the explanation text appears one point at a time — like a Professor Of How explainer. Ask for it explicitly, e.g. *"is image ko video me convert karo"*, and the agent uses the animation plan from the skill / `compose_animation_prompt`.


## What you get

- A portable `SKILL.md` that guides agents to plan a strong visual, map colours to meaning and protect technical accuracy.
- An optional local MCP server with `compose_visual_prompt`, `compose_animation_prompt`, `animate_visual` (deterministic still → explainer video) and `render_visual` tools.
- A ready-to-upload ZIP of the skill in GitHub Releases.
- No image-provider account or API key is needed to use the skill with an image tool already available in your agent.

## Use the skill with any agent

1. Download `prismforge-skill-v1.0.6.zip` from the [latest skill ZIP](https://github.com/bhedanikhilkumar-code/prismforge-visual-skill/releases/latest/download/prismforge-skill-v1.0.6.zip) and unzip it. It contains a `prismforge/SKILL.md` folder.
2. Install that `prismforge` folder in your agent's skills directory. If your agent has no standard skill folder, attach or open `SKILL.md` as project instructions and ask the agent to follow it.
3. Give your agent a topic, the key facts to show, who the image is for, and the format. For example:

   > Make a vivid 3D educational visual of a galvanic cell. Show zinc oxidation at the anode, electron flow through the wire, copper-ion reduction at the cathode, and the salt bridge. Use red for oxidation, blue for reduction and yellow for electron flow. Keep labels short and accurate.

   > Create a clean 3D cutaway showing how light stays inside an optical-fibre core by total internal reflection. Highlight the core and cladding in contrasting colours; include only these labels: Core, Cladding, Light ray.

The agent uses its own image-generation capability. The skill does not require a specific model, vendor, paid account, or MCP server.

### Claude Code

Install globally for your account:

```bash
python3 scripts/install_skill.py --agent claude-code
```

Or copy `skill/prismforge/` into `~/.claude/skills/prismforge/` yourself. To install in one project, use `--agent claude-code --scope project --project /path/to/project`. Then ask Claude Code to create a visual; the skill loads when relevant. See [Claude's skill guide](https://code.claude.com/docs/en/skills).

### Google Antigravity

```bash
python3 scripts/install_skill.py --agent antigravity
```

This installs globally to `~/.gemini/antigravity/skills/prismforge/`. For a single workspace, use `--agent antigravity --scope project --project /path/to/workspace`; the project destination is `.agents/skills/prismforge/`. Restart or refresh the agent if it does not discover the new skill. See [Antigravity skills](https://antigravity.google/docs/ide/skills).

### Other agents

Use the ZIP's `prismforge/SKILL.md` wherever your agent loads skills. Skill discovery differs between agents; if it has no skill support, paste or attach the file as its instructions. The visual-generation tool still needs to be available in that agent.

## Optional: connect the MCP server

The skill can work without MCP. Add the server if you want your agent to build a consistent prompt with `compose_visual_prompt`, or have the server render the image and return it to the agent.

### 1. Install the server

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/bhedanikhilkumar-code/prismforge-visual-skill.git
cd prismforge-visual-skill/mcp_server
uv sync
```

### 2. Add the local server to your agent

Replace `/ABSOLUTE/PATH/prismforge-visual-skill` with the folder where you cloned this repository. The MCP server uses the local stdio transport; it does not expose a network port.

Claude Code:

```bash
claude mcp add --transport stdio prismforge -- uv --directory /ABSOLUTE/PATH/prismforge-visual-skill/mcp_server run prismforge-mcp
```

Claude Desktop: add this entry under `mcpServers` in its `claude_desktop_config.json` (keep any existing entries):

```json
{
  "mcpServers": {
    "prismforge": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/prismforge-visual-skill/mcp_server", "run", "prismforge-mcp"]
    }
  }
}
```

Google Antigravity: add the entry to `~/.gemini/config/mcp_config.json`, or the workspace's `.agents/mcp_config.json`:

```json
{
  "mcpServers": {
    "prismforge": {
      "command": "uv",
      "args": ["--directory", "/ABSOLUTE/PATH/prismforge-visual-skill/mcp_server", "run", "prismforge-mcp"]
    }
  }
}
```

Antigravity can also register a local server with its CLI. Check `agy mcp --help` for the syntax on your installed version. Official guide: [Antigravity MCP](https://antigravity.google/docs/mcp/).

Restart the agent after saving its MCP settings. Ask it to use the PrismForge skill and MCP server; the skill gives the visual direction, and MCP gives the agent tools to compose or render.

### 3. Optional image rendering via an OpenAI-compatible API

`render_visual` is optional. To render directly through MCP, set these environment variables for the MCP process:

```text
PRISMFORGE_IMAGE_API_URL=https://your-image-service.example/v1
PRISMFORGE_IMAGE_API_KEY=your-secret-key
PRISMFORGE_IMAGE_MODEL=your-image-model
```

The configured service must accept `POST /images/generations` with a bearer API key and return either `data[0].b64_json` or `data[0].url`. PrismForge sends one prompt, one image, and a requested canvas size. Set `PRISMFORGE_OUTPUT_DIR` if you want saved copies in a specific directory; otherwise images go to `./generated` relative to the MCP server's working directory.

Keep the API key in your operating system's secret/environment settings. Do not commit it to this repository or paste it into a prompt. If you do not configure an API, use the image tool already available in your agent; prompt composition still works in MCP.

## Example workflow

1. Ask the agent to identify the central idea and essential facts from your source.
2. Have it call `compose_visual_prompt` with the topic, key points, audience and desired format.
3. Render with the agent's image tool, or call `render_visual` if the optional API is configured.
4. Inspect the result. Correct equations, arrows, labels and colour meanings before sharing or studying from it.
5. (Optional, only on your go-ahead) Ask for animation: call `compose_animation_prompt`, then `animate_visual` with scenes. Deliver still + video together.

## Project layout

```text
skill/prismforge/SKILL.md       Portable agent instructions
mcp_server/                     Optional local MCP server
scripts/install_skill.py        Copy skill to Claude Code or Antigravity
examples/                       MCP config examples
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, tests, style guidance and pull-request steps. PrismForge is MIT-licensed; see [LICENSE](LICENSE).
