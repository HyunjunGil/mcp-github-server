#!/usr/bin/env python3
"""
GitHub MCP Server - HTTP 모드 실행
웹 API로 사용
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.github_mcp_server.server import run_http
from src.github_mcp_server.config import get_settings

if __name__ == "__main__":
    settings = get_settings()
    run_http(host=settings.HTTP_HOST, port=settings.HTTP_PORT)
