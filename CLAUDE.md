# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an MCP (Model Context Protocol) server that enables Claude Code to interact with Pulse workflows. It exposes Pulse workflow operations as MCP tools, allowing workflow creation, node management, edge connections, and publishing.

## Development Commands

```bash
# Install dependencies (editable mode)
pip install -e ".[dev]"
# or with uv
uv pip install -e ".[dev]"

# Run the server locally
python -m pulse_workflow_mcp

# Run tests
pytest tests/

# Run a single test
pytest tests/test_server.py::TestConfig::test_config_defaults
```

## Environment Variables

```bash
export PULSE_API_URL="http://localhost:5001"  # Pulse instance URL
export PULSE_API_KEY="your-api-key"           # Console API key (required)
export PULSE_APP_ID="your-app-id"             # Optional: default app ID
```

## Architecture

```
src/pulse_workflow_mcp/
├── server.py           # Main MCP server, tool definitions, and call_tool handler
├── dify_client.py      # PulseClient - HTTP client for Pulse API operations
├── config.py           # Configuration via pydantic-settings
├── prompts/            # MCP prompt templates (workflow_context, discovery, etc.)
└── resources/          # MCP resources (workflow state, node type schemas)
```

### Key Components

**server.py**: Defines all MCP tools (40+ tools) in `_get_all_tools()` and routes tool calls in `call_tool()`. Tools are organized into categories:
- App management: `list_apps`, `select_app`, `create_app`
- Node operations: `add_node`, `edit_node`, `delete_node`, `batch_add_nodes`
- Edge operations: `connect_nodes`, `disconnect_nodes`
- Discovery: `list_node_types`, `get_node_schema`, `list_models`, `list_datasets`
- Workflow: `view_workflow`, `validate_workflow`, `publish_workflow`

**dify_client.py**: `PulseClient` class handles all Pulse API communication. Key methods:
- Workflow CRUD via `get_workflow()`, `sync_workflow()`, `publish_workflow()`
- Node/edge manipulation through graph operations
- Auto-initializes workflows for new apps with start node (and LLM+answer for advanced-chat mode)

**resources/node_types.py**: Static schemas for node types (start, end, llm, code, etc.) organized by category (control, ai, transform, external)

### Data Flow

1. Claude Code sends MCP tool call
2. `server.py` routes to appropriate handler in `call_tool()`
3. Handler uses `PulseClient` to fetch/modify workflow via Pulse REST API
4. Response returned as compact JSON to minimize tokens

### Workflow Graph Structure

Workflows use ReactFlow format:
- Nodes have `id`, `type: "custom"`, `data: {type, title, ...config}`, `position`
- Edges have `id`, `source`, `target`, `sourceHandle`, `targetHandle`
- The `hash` field is used for optimistic locking (WorkflowNotSyncError on conflict)

## Testing

Tests use pytest-asyncio. Mock the config and client:

```python
@pytest.fixture
def mock_config(self):
    mock_cfg = MagicMock()
    mock_cfg.api_url = "http://test.com"
    mock_cfg.api_key = "test-key"
    mock_cfg.app_id = "test-app"
    with patch("pulse_workflow_mcp.dify_client.get_config", return_value=mock_cfg):
        yield mock_cfg
```

## Node Types

| Category    | Types                                                                           |
|-------------|---------------------------------------------------------------------------------|
| Control     | start, end, answer, if-else, iteration, loop                                    |
| AI          | llm, agent, knowledge-retrieval, question-classifier, parameter-extractor       |
| Transform   | code, template-transform, variable-assigner, variable-aggregator, assigner      |
| External    | http-request, tool                                                              |

For nodes without default schemas (start, end, answer, agent, etc.), guidance is provided in `NODE_CONFIG_GUIDANCE` dict in server.py.

## MCP Resources

- `pulse://workflow/current` - Current workflow JSON
- `pulse://workflow/node-types` - Node type schemas
- `pulse://workflow/summary` - Human-readable workflow summary

## Error Handling

- `PulseClientError`: Base exception for API errors
- `WorkflowNotSyncError`: Hash mismatch (concurrent edit) - refetch and retry
