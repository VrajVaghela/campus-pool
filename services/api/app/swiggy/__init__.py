"""Swiggy MCP adapter. Mock by default. Live mode is read-only."""

from app.swiggy.adapter import build_adapter

__all__ = ["build_adapter"]
