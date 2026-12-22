When you build an MCP server, the natural first move is to mirror your existing API. You have a REST endpoint for creating users, so you make a `create_user` tool. You have one for listing orders, so you make a `list_orders` tool. Fifteen endpoints become fifteen tools, each a thin wrapper that translates JSON-RPC to HTTP and passes the response back.

And it works, at least in your test harness, where the agent calls the tools and gets data back. Then you connect the server to a real conversation with twenty other MCP servers loaded. Now the agent picks the wrong tools, hallucinates parameter values, and burns half its context window on tool definitions it never uses.

MCP itself isn't at fault here. APIs were designed for a different consumer: a developer who reads the documentation, bookmarks the three endpoints they need, and writes code that calls them in the right order with the right parameters. An LLM sees every tool definition at once, including all the parameter descriptions and schemas. It has to pick from that pile on every turn, and each definition costs tokens whether the tool gets called or not.

Anthropic's engineering team [warns about exactly this](https://www.anthropic.com/engineering/writing-tools-for-agents): "A common error we've observed is tools that merely wrap existing software functionality or API endpoints." AWS [describes two failure modes](https://aws.amazon.com/blogs/machine-learning/mcp-tool-design-practical-approaches-and-tradeoffs/): "bloat" (tool definitions consuming context on every call whether used or not) and "confusion" (models picking wrong tools as context fills). Both are telling you to treat MCP tool design as [context engineering](/context-engineering-101/) rather than API design.

## How many tools is too many

There's no single number, but there is some data.

[Tool-selection accuracy drops below 90%](https://arxiv.org/abs/2606.30317) between 10 and 15 tools for Claude Haiku 4.5, and between 20 and 30 tools for Sonnet 4. Bigger models tolerate more tools, but none of them are immune. GitHub's MCP server [grew to over 100 tools](https://www.zenml.io/llmops-database/building-and-scaling-a-production-mcp-server-for-developer-tooling) after a month of community contributions, which degraded agent capabilities, and it was cut back to about 40.

Teams tend to start by exposing everything and then find out that more tools means worse results. Cutting the count doesn't have to mean losing functionality. You can consolidate related operations into higher-level tools that match what users actually ask for.

Take a project management API with separate endpoints for creating issues, assigning them, setting priority, adding labels, and linking to epics. That's five tool definitions in the context window, and a workflow where the agent has to sequence five calls correctly. With a single `manage_issue` tool that accepts an action parameter and handles the orchestration internally, the agent only has to pick the right tool. It no longer has to pick five and get the order right.

AWS [lays out a progression](https://aws.amazon.com/blogs/machine-learning/mcp-tool-design-practical-approaches-and-tradeoffs/) from V1 (raw API passthrough) through V6 (agent-as-tool) and concludes that no single version wins across all dimensions. Raw passthrough is easiest to build but hardest for agents to use. Fully orchestrated tools are great for agents but expensive to maintain. Where you should land depends on how complex the workflow is and how often the agent needs fine-grained control over individual steps.

The per-server count is only half of it. In any real setup you're connecting several MCP servers at once, and their definitions stack up in the same context window. Being selective about which servers you connect matters at least as much as being selective about which tools each one exposes.

Claude Code's configuration hierarchy helps with this on the client side. You define MCP servers at user, project, or directory scope, and project-level configs override what's active for a specific codebase. A Kubernetes project gets your cluster tools, a documentation project gets your writing tools, and nothing bleeds across. [cc-setup](https://github.com/cc-deck/cc-setup) wraps this in a terminal UI for managing servers, permissions, and plugins per project from a central registry.
