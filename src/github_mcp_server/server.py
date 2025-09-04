from fastmcp import FastMCP
from .tools import (
    user_tools, repo_tools, file_tools, 
    pr_tools, issue_tools
)
from .config import get_settings
import logging

# FastMCP 서버 인스턴스 생성
mcp = FastMCP(
    name="GitHub MCP Server",
    version="1.0.0"
)

# 설정 로드
settings = get_settings()

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# 모든 도구 모듈을 서버에 등록
def register_all_tools():
    """모든 GitHub 도구를 MCP 서버에 등록"""
    
    # 사용자 관련 도구
    user_tools.register_tools(mcp)
    
    # 리포지토리 관련 도구  
    repo_tools.register_tools(mcp)
    
    # 파일 관련 도구
    file_tools.register_tools(mcp)
    
    # PR 관련 도구
    pr_tools.register_tools(mcp)
    
    # 이슈 관련 도구
    issue_tools.register_tools(mcp)
    
    logger.info("모든 GitHub MCP 도구가 등록되었습니다")


# 도구 등록 실행
register_all_tools()


# 서버 상태 확인용 리소스
@mcp.resource("server://status")
def get_server_status():
    """서버 상태 정보 반환"""
    return {
        "name": "GitHub MCP Server",
        "version": "1.0.0",
        "status": "running",
        "github_token_configured": bool(settings.GITHUB_TOKEN),
        "registered_tools": len(mcp._tools) if hasattr(mcp, '_tools') else 0,
        "supported_transports": ["stdio", "http"]
    }


# 도구 사용 가이드 리소스
@mcp.resource("github://usage-guide")
def get_usage_guide():
    """GitHub MCP Server 사용 가이드"""
    return """
# GitHub MCP Server 사용 가이드

## 사용자 정보 조회
- get_user_info: 현재 사용자 정보 조회
- get_user_repos: 사용자 리포지토리 목록 조회

## 리포지토리 관리
- create_repository: 새 리포지토리 생성
- get_repository_info: 리포지토리 정보 조회
- list_repository_contents: 리포지토리 파일 목록 조회
- create_branch: 새 브랜치 생성

## 파일 관리
- get_file_content: 파일 내용 조회
- create_file: 새 파일 생성
- update_file: 기존 파일 수정
- delete_file: 파일 삭제

## Pull Request 관리  
- create_pull_request: 새 PR 생성
- list_pull_requests: PR 목록 조회

## 이슈 관리
- create_issue: 새 이슈 생성
- list_issues: 이슈 목록 조회  
- update_issue: 이슈 수정
- close_issue: 이슈 닫기
"""


def run_stdio():
    """stdio 모드로 서버 실행 (Claude/Cursor용)"""
    logger.info("GitHub MCP Server starting in STDIO mode...")
    mcp.run(transport="stdio")


def run_http(host: str = "0.0.0.0", port: int = 8080):
    """HTTP 모드로 서버 실행 (웹 API용)"""
    logger.info(f"GitHub MCP Server starting in HTTP mode on {host}:{port}...")
    mcp.run(transport="http", host=host, port=port)


# 개발용 디버그 모드
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--http":
        # HTTP 모드 실행
        run_http()
    else:
        # 기본값: stdio 모드 실행
        run_stdio()
