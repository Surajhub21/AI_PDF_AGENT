"""
Tests for the agent tools.
"""

import pytest
from app.agent.tools import ToolRegistry


class TestToolRegistry:
    """Test the tool registry."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.registry = ToolRegistry()
    
    def test_tool_registry_initialization(self):
        """Test that tool registry initializes with all tools."""
        tools = self.registry.list_tools()
        assert len(tools) > 0
        assert "extract_pdf_text" in tools
        assert "generate_html" in tools
        assert "convert_html_to_pdf" in tools
    
    def test_get_tool(self):
        """Test getting a specific tool."""
        tool = self.registry.get_tool("extract_pdf_text")
        assert tool is not None
    
    def test_get_nonexistent_tool(self):
        """Test getting a tool that doesn't exist."""
        tool = self.registry.get_tool("nonexistent_tool")
        assert tool is None

