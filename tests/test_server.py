"""Tests for the Pulse Workflow MCP Server."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from pulse_workflow_mcp.config import Config
from pulse_workflow_mcp.dify_client import PulseClient


class TestConfig:
    """Tests for configuration management."""

    def test_config_defaults(self, monkeypatch):
        """Test default configuration values."""
        # Clear env vars to test defaults
        monkeypatch.delenv("PULSE_API_URL", raising=False)
        monkeypatch.delenv("PULSE_API_KEY", raising=False)
        monkeypatch.delenv("PULSE_APP_ID", raising=False)
        config = Config(_env_file=None)
        assert config.api_url == "http://localhost:5001"
        assert config.api_key == ""
        assert config.app_id == ""
        assert config.timeout == 30.0

    def test_config_validation_missing_api_key(self, monkeypatch):
        """Test validation fails when API key is missing."""
        monkeypatch.delenv("PULSE_API_KEY", raising=False)
        config = Config(_env_file=None)
        errors = config.validate_config()
        assert "PULSE_API_KEY is required" in errors

    def test_config_validation_passes(self, monkeypatch):
        """Test validation passes with required fields."""
        monkeypatch.setenv("PULSE_API_KEY", "test-key")
        config = Config(_env_file=None)
        errors = config.validate_config()
        assert len(errors) == 0

    def test_console_api_base(self, monkeypatch):
        """Test console API URL generation."""
        monkeypatch.setenv("PULSE_API_URL", "http://example.com")
        config = Config(_env_file=None)
        assert config.console_api_base == "http://example.com/console/api"

    def test_workflow_draft_url(self, monkeypatch):
        """Test workflow draft URL generation."""
        monkeypatch.setenv("PULSE_API_URL", "http://example.com")
        monkeypatch.setenv("PULSE_APP_ID", "my-app")
        config = Config(_env_file=None)
        assert config.workflow_draft_url == "http://example.com/console/api/apps/my-app/workflows/draft"

    def test_get_workflow_draft_url_with_app_id(self, monkeypatch):
        """Test workflow draft URL generation with explicit app_id."""
        monkeypatch.setenv("PULSE_API_URL", "http://example.com")
        monkeypatch.setenv("PULSE_APP_ID", "default-app")
        config = Config(_env_file=None)
        url = config.get_workflow_draft_url("override-app")
        assert url == "http://example.com/console/api/apps/override-app/workflows/draft"

    def test_get_workflow_draft_url_no_app_id_raises(self, monkeypatch):
        """Test workflow draft URL raises when no app_id."""
        monkeypatch.setenv("PULSE_API_URL", "http://example.com")
        monkeypatch.delenv("PULSE_APP_ID", raising=False)
        config = Config(_env_file=None)
        with pytest.raises(ValueError, match="No app_id provided"):
            config.get_workflow_draft_url()


class TestPulseClient:
    """Tests for the Pulse API client."""

    @pytest.fixture
    def mock_config(self):
        """Create a mock config."""
        mock_cfg = MagicMock()
        mock_cfg.api_url = "http://test.com"
        mock_cfg.api_key = "test-key"
        mock_cfg.app_id = "test-app"
        mock_cfg.timeout = 30.0
        with patch("pulse_workflow_mcp.dify_client.get_config", return_value=mock_cfg):
            yield mock_cfg

    @pytest.fixture
    def client(self, mock_config):  # noqa: ARG002
        """Create a test client."""
        return PulseClient()

    def test_client_initialization(self, client):
        """Test client initializes with config values."""
        assert client.api_url == "http://test.com"
        assert client.api_key == "test-key"
        assert client.app_id == "test-app"

    def test_create_node(self, client):
        """Test node creation."""
        node = client.create_node(
            node_type="llm",
            title="Test LLM",
            config={"model": {"provider": "openai"}},
            position={"x": 100, "y": 200},
            graph={"nodes": [], "edges": []},
        )

        assert "id" in node
        assert node["type"] == "custom"
        assert node["data"]["type"] == "llm"
        assert node["data"]["title"] == "Test LLM"
        assert node["data"]["model"]["provider"] == "openai"
        assert node["position"] == {"x": 100, "y": 200}

    def test_create_node_auto_title(self, client):
        """Test node creation with auto-generated title."""
        node = client.create_node(
            node_type="http-request",
            title=None,
            config=None,
            position=None,
            graph={"nodes": [], "edges": []},
        )

        assert node["data"]["title"] == "Http Request"

    def test_create_edge(self, client):
        """Test edge creation."""
        edge = client.create_edge(
            source_id="node-1",
            target_id="node-2",
            source_handle="source",
            target_handle="target",
        )

        assert "id" in edge
        assert edge["source"] == "node-1"
        assert edge["target"] == "node-2"
        assert edge["sourceHandle"] == "source"
        assert edge["targetHandle"] == "target"

    def test_calculate_position_empty_graph(self, client):
        """Test position calculation for empty graph."""
        position = client.calculate_position({"nodes": [], "edges": []})
        assert position == {"x": 100, "y": 100}

    def test_calculate_position_with_nodes(self, client):
        """Test position calculation with existing nodes."""
        graph = {
            "nodes": [
                {"position": {"x": 100, "y": 100}},
                {"position": {"x": 200, "y": 200}},
            ],
            "edges": [],
        }
        position = client.calculate_position(graph)

        assert position["x"] == 450  # max_x (200) + 250
        assert position["y"] == 150  # avg_y (150)


class TestWorkflowValidation:
    """Tests for workflow validation."""

    @pytest.fixture
    def mock_config(self):
        """Create a mock config."""
        mock_cfg = MagicMock()
        mock_cfg.api_url = "http://test.com"
        mock_cfg.api_key = "test-key"
        mock_cfg.app_id = "test-app"
        mock_cfg.timeout = 30.0
        with patch("pulse_workflow_mcp.dify_client.get_config", return_value=mock_cfg):
            yield mock_cfg

    @pytest.fixture
    def client(self, mock_config):  # noqa: ARG002
        """Create a test client."""
        return PulseClient()

    @pytest.mark.asyncio
    async def test_validate_empty_workflow(self, client):
        """Test validation of empty workflow."""
        client.get_workflow = AsyncMock(
            return_value={
                "graph": {"nodes": [], "edges": []},
            }
        )

        result = await client.validate_workflow()

        assert result["valid"] is False
        assert any(e["type"] == "missing_start" for e in result["errors"])

    @pytest.mark.asyncio
    async def test_validate_workflow_multiple_starts(self, client):
        """Test validation detects multiple start nodes."""
        client.get_workflow = AsyncMock(
            return_value={
                "graph": {
                    "nodes": [
                        {"id": "1", "data": {"type": "start"}},
                        {"id": "2", "data": {"type": "start"}},
                    ],
                    "edges": [],
                },
            }
        )

        result = await client.validate_workflow()

        assert result["valid"] is False
        assert any(e["type"] == "multiple_starts" for e in result["errors"])

    @pytest.mark.asyncio
    async def test_validate_workflow_invalid_edge(self, client):
        """Test validation detects invalid edges."""
        client.get_workflow = AsyncMock(
            return_value={
                "graph": {
                    "nodes": [{"id": "1", "data": {"type": "start"}}],
                    "edges": [{"source": "1", "target": "nonexistent"}],
                },
            }
        )

        result = await client.validate_workflow()

        assert result["valid"] is False
        assert any(e["type"] == "invalid_edge" for e in result["errors"])

    @pytest.mark.asyncio
    async def test_validate_valid_workflow(self, client):
        """Test validation of valid workflow."""
        client.get_workflow = AsyncMock(
            return_value={
                "graph": {
                    "nodes": [
                        {"id": "1", "data": {"type": "start"}},
                        {"id": "2", "data": {"type": "llm"}},
                        {"id": "3", "data": {"type": "end"}},
                    ],
                    "edges": [
                        {"source": "1", "target": "2"},
                        {"source": "2", "target": "3"},
                    ],
                },
            }
        )

        result = await client.validate_workflow()

        assert result["valid"] is True
        assert len(result["errors"]) == 0


class TestNodeTypes:
    """Tests for node type schemas."""

    def test_node_types_schema_exists(self):
        """Test that node types schema is defined."""
        from pulse_workflow_mcp.resources.node_types import NODE_TYPES_SCHEMA

        assert "start" in NODE_TYPES_SCHEMA
        assert "llm" in NODE_TYPES_SCHEMA
        assert "code" in NODE_TYPES_SCHEMA
        assert "http-request" in NODE_TYPES_SCHEMA

    def test_node_type_has_required_fields(self):
        """Test that node types have required fields."""
        from pulse_workflow_mcp.resources.node_types import NODE_TYPES_SCHEMA

        for node_type, schema in NODE_TYPES_SCHEMA.items():
            assert "name" in schema, f"{node_type} missing 'name'"
            assert "description" in schema, f"{node_type} missing 'description'"
            assert "category" in schema, f"{node_type} missing 'category'"

    def test_node_categories_exist(self):
        """Test that node categories are defined."""
        from pulse_workflow_mcp.resources.node_types import NODE_CATEGORIES

        assert "control" in NODE_CATEGORIES
        assert "ai" in NODE_CATEGORIES
        assert "transform" in NODE_CATEGORIES
        assert "external" in NODE_CATEGORIES
