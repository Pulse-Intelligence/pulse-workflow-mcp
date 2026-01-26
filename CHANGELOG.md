# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.4] - 2025-01-26

### Removed

- `human-input` node type (exists in backend API but not supported in frontend)

## [0.1.3] - 2025-01-26

### Added

- Comprehensive default configs for all node types matching frontend defaults
- Support for: start, end, if-else, iteration, loop, llm, agent, knowledge-retrieval, question-classifier, parameter-extractor, document-extractor, list-operator, assigner, variable-assigner, variable-aggregator, http-request, data-source, knowledge-base, trigger-plugin, trigger-webhook, trigger-schedule

## [0.1.2] - 2025-01-26

### Added

- `--version` flag to display version
- Version displayed in `--help` output

## [0.1.1] - 2025-01-26

### Added

- Default config for `tool` node type (tool_parameters, tool_configurations, tool_node_version)
- CLI with `install-skills`, `uninstall-skills` commands
- Bundled Claude Code skills (`/pulse`, `/pulse-create`, `/pulse-edit`, `/pulse-publish`)

### Changed

- Updated README with `uvx` as recommended installation method
- Simplified Claude Code configuration examples

## [0.1.0] - 2025-01-26

### Added

- Initial release
- MCP server with 40+ tools for Pulse workflow management
- App management: `list_apps`, `select_app`, `create_app`
- Node operations: `add_node`, `edit_node`, `delete_node`, `batch_add_nodes`
- Edge operations: `connect_nodes`, `disconnect_nodes`, `list_edges`
- Discovery tools: `list_node_types`, `get_node_schema`, `list_models`, `list_datasets`
- Workflow operations: `view_workflow`, `validate_workflow`, `publish_workflow`
- Sticky notes support: `add_note`, `edit_note`, `delete_note`
- MCP resources: `pulse://workflow/current`, `pulse://workflow/node-types`, `pulse://workflow/summary`
- MCP prompts: `workflow_context`, `discovery_workflow`, `add_rag_pipeline`, `add_llm_chain`
- HTTP client with connection pooling and retry logic
- Comprehensive test suite

[Unreleased]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/compare/v0.1.4...HEAD
[0.1.4]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Pulse-Intelligence/pulse-workflow-mcp/releases/tag/v0.1.0
