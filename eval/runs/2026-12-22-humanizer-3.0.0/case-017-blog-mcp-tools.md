The most natural thing to do when building an MCP server is to mirror your existing API. You have a REST endpoint for creating users, so you make a `create_user` tool. You have one for listing orders, so you make a `list_orders` tool. Fifteen endpoints become fifteen tools, each one a thin wrapper that translates JSON-RPC to HTTP and passes the response back.

It works. The agent can call the tools, they return data, and everything looks fine in your test harness. Then you connect it to a real conversation with twenty other MCP servers loaded. The agent starts picking the wrong tools and hallucinating parameter values, and it burns half its context window on tool definitions it never uses.

MCP itself isn't the problem. APIs were designed for a fundamentally different consumer. A developer reads documentation, bookmarks the three endpoints they need, and writes code that calls them in the right order with the right parameters. An LLM sees every tool definition at once, including every parameter description and schema. It has to pick the right tool from that pile on every turn, and each definition costs tokens whether the tool gets called or not.

Anthropic's engineering team [put it directly](https://www.anthropic.com/engineering/writing-tools-for-agents): "A common error we've observed is tools that merely wrap existing software functionality or API endpoints." AWS [describes the same problem](https://aws.amazon.com/blogs/machine-learning/mcp-tool-design-practical-approaches-and-tradeoffs/) as two failure modes: "bloat" (tool definitions consuming context on every call whether used or not) and "confusion" (models picking wrong tools as context fills). Both companies reached the same conclusion from different directions: MCP tool design is a [context engineering](/context-engineering-101/) problem rather than an API design problem.

## How many tools is too many

There's no single number, but the data points all show results getting worse as tools are added.

[Tool-selection accuracy drops below 90%](https://arxiv.org/abs/2606.30317) between 10 and 15 tools for Claude Haiku 4.5, and between 20 and 30 tools for Sonnet 4. Bigger models tolerate more tools, but none of them are immune. GitHub's MCP server [grew to over 100 tools](https://www.zenml.io/llmops-database/building-and-scaling-a-production-mcp-server-for-developer-tooling) after a month of community contributions, degraded agent capabilities, and got cut back to about 40.

In every case, teams start by exposing everything and only then discover the cost. They can reduce the count without removing functionality, by consolidating related operations into higher-level tools that match what users actually ask for.

Consider a project management API with separate endpoints for creating issues, assigning them, setting priority, adding labels, and linking to epics. That's five tool definitions in the context window and a workflow that requires the agent to sequence five calls correctly. A single `manage_issue` tool that accepts an action parameter and handles the orchestration internally gives the model one decision point instead of five: "pick the right tool" rather than "pick the right five tools in the right order."

AWS [calls this the progression](https://aws.amazon.com/blogs/machine-learning/mcp-tool-design-practical-approaches-and-tradeoffs/) from V1 (raw API passthrough) through V6 (agent-as-tool), and concludes that no single version wins across all dimensions. Raw passthrough is easiest to build but hardest for agents to use. Fully orchestrated tools are great for agents but expensive to maintain. The right level depends on how complex the workflow is and how often the agent needs fine-grained control over individual steps.

The number of tools per server is only part of the picture. In any real setup, you're connecting multiple MCP servers at once, and each one adds its definitions to the same context window. Being selective about which servers you connect matters at least as much as being selective about which tools each server exposes.

Claude Code's configuration hierarchy helps with this on the client side. You define MCP servers at user, project, or directory scope, with project-level configs overriding what's active for a specific codebase. A Kubernetes project gets your cluster tools, a documentation project gets your writing tools, and nothing bleeds across. [cc-setup](https://github.com/cc-deck/cc-setup) wraps this in a terminal UI for managing servers, permissions, and plugins per project from a central registry.
