"""
Tests for the HTML and PDF renderers.
"""

import pytest
from app.renderer.html_generator import HTMLGenerator


class TestHTMLGenerator:
    """Test the HTML generator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = HTMLGenerator()
    
    def test_generate_custom_html(self):
        """Test generating custom HTML."""
        template = "<h1>{{ title }}</h1><p>{{ content }}</p>"
        context = {"title": "Test", "content": "Test content"}
        
        result = self.generator.generate_custom(template, context)
        assert "<h1>Test</h1>" in result
        assert "<p>Test content</p>" in result
    
    def test_add_css_styling(self):
        """Test adding CSS styling to HTML."""
        html = "<h1>Test</h1>"
        css = "h1 { color: red; }"
        
        result = self.generator.add_css_styling(html, css)
        assert "<style>" in result
        assert "color: red;" in result

