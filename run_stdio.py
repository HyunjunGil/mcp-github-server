#!/usr/bin/env python3
"""
GitHub MCP Server - stdio 모드 실행
Claude, Cursor 등의 에이전트에서 사용
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.github_mcp_server.server import run_stdio

if __name__ == "__main__":
    run_stdio()
