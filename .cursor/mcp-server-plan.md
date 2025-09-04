# GitHub MCP Server 구현 계획서

## 프로젝트 개요
FastMCP를 사용한 GitHub 통합 MCP Server 구현
- **목적**: GitHub API를 활용한 완전한 Git 워크플로우 자동화 도구 제공
- **지원 기능**: 사용자 조회, 리포지토리 관리, 파일 수정, 커밋/푸시, PR/이슈 관리
- **통신 방식**: stdio(Claude/Cursor용) + HTTP(웹 API용) **동시 지원**
- **언어**: Python 3.8+ with FastMCP

## 핵심 요구사항
1. **GitHub 기능**: 사용자 정보, 레포 생성, 파일 수정, 커밋, 푸시, PR 생성, 이슈 생성
2. **이중 통신 지원**: stdio 방식 + HTTP 방식 동시 사용 가능
3. **FastMCP 활용**: 최신 FastMCP 2.0 프레임워크 사용
4. **완전한 Git 워크플로우**: 실무에서 사용 가능한 수준의 기능 제공

## 기술 스택
```
Python 3.8+
├── fastmcp (MCP 프레임워크)
├── httpx (비동기 HTTP 클라이언트, GitHub API용)
├── GitPython (로컬 Git 작업용)
├── pydantic (데이터 검증)
├── python-dotenv (환경변수 관리)
└── uvicorn (HTTP 모드 서버)
```

## 프로젝트 구조
```
github-mcp-server/
├── src/
│   └── github_mcp_server/
│       ├── __init__.py
│       ├── server.py            # FastMCP 서버 메인
│       ├── github_client.py     # GitHub API 클라이언트
│       ├── git_operations.py    # 로컬 Git 작업
│       ├── tools/               # MCP 도구들
│       │   ├── __init__.py
│       │   ├── user_tools.py    # 사용자 정보 조회
│       │   ├── repo_tools.py    # 리포지토리 관리
│       │   ├── file_tools.py    # 파일 수정
│       │   ├── commit_tools.py  # 커밋/푸시
│       │   ├── pr_tools.py      # Pull Request 관리
│       │   └── issue_tools.py   # 이슈 관리
│       ├── models.py            # Pydantic 모델
│       └── config.py            # 설정 관리
├── .env                         # 환경변수 (Git 제외)
├── .env.example                 # 환경변수 템플릿 (Git 포함)
├── .gitignore                   # .env 파일 제외
├── requirements.txt
├── README.md
├── run_stdio.py                 # stdio 모드 실행
└── run_http.py                  # HTTP 모드 실행
```

## 핵심 구현 요소

### 1. FastMCP 서버 메인 (server.py)
```python
from fastmcp import FastMCP
from .tools import (
    user_tools, repo_tools, file_tools, 
    commit_tools, pr_tools, issue_tools
)
from .config import get_settings
import logging

# FastMCP 서버 인스턴스 생성
mcp = FastMCP(
    name="GitHub MCP Server",
    version="1.0.0",
    description="Complete GitHub integration MCP server"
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
    
    # 커밋/푸시 관련 도구
    commit_tools.register_tools(mcp)
    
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
        "registered_tools": len(mcp._tools),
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

## 파일 관리
- get_file_content: 파일 내용 조회
- create_file: 새 파일 생성
- update_file: 기존 파일 수정
- delete_file: 파일 삭제

## Git 작업
- commit_changes: 변경사항 커밋
- push_changes: 원격 저장소에 푸시
- create_branch: 새 브랜치 생성

## Pull Request 관리  
- create_pull_request: 새 PR 생성
- list_pull_requests: PR 목록 조회
- update_pull_request: PR 수정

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
```

### 2. GitHub API 클라이언트 (github_client.py)
```python
import httpx
import base64
from typing import Dict, Any, List, Optional
import logging
from .config import get_settings

class GitHubClient:
    """GitHub API와의 통신을 담당하는 클라이언트"""
    
    def __init__(self):
        settings = get_settings()
        self.token = settings.GITHUB_TOKEN
        self.base_url = "https://api.github.com"
        
        if not self.token:
            raise ValueError("GITHUB_TOKEN이 설정되지 않았습니다")
        
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers=self.headers
        )
        
        self.logger = logging.getLogger(__name__)
    
    async def get_user_info(self) -> Dict[str, Any]:
        """현재 사용자 정보 조회"""
        response = await self.client.get(f"{self.base_url}/user")
        response.raise_for_status()
        return response.json()
    
    async def get_user_repos(self, username: Optional[str] = None, 
                           type: str = "all", per_page: int = 30) -> List[Dict[str, Any]]:
        """사용자 리포지토리 목록 조회"""
        if username:
            url = f"{self.base_url}/users/{username}/repos"
        else:
            url = f"{self.base_url}/user/repos"
        
        params = {"type": type, "per_page": per_page}
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        return response.json()
    
    async def create_repository(self, name: str, description: str = "", 
                              private: bool = False, auto_init: bool = True) -> Dict[str, Any]:
        """새 리포지토리 생성"""
        data = {
            "name": name,
            "description": description,
            "private": private,
            "auto_init": auto_init
        }
        
        response = await self.client.post(f"{self.base_url}/user/repos", json=data)
        response.raise_for_status()
        return response.json()
    
    async def get_repository_info(self, owner: str, repo: str) -> Dict[str, Any]:
        """리포지토리 정보 조회"""
        response = await self.client.get(f"{self.base_url}/repos/{owner}/{repo}")
        response.raise_for_status()
        return response.json()
    
    async def get_repository_contents(self, owner: str, repo: str, 
                                    path: str = "") -> List[Dict[str, Any]]:
        """리포지토리 파일/폴더 목록 조회"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()
    
    async def get_file_content(self, owner: str, repo: str, path: str) -> Dict[str, Any]:
        """파일 내용 조회"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        response = await self.client.get(url)
        response.raise_for_status()
        
        file_data = response.json()
        if file_data.get("encoding") == "base64":
            # Base64 디코딩
            content = base64.b64decode(file_data["content"]).decode("utf-8")
            file_data["decoded_content"] = content
        
        return file_data
    
    async def create_or_update_file(self, owner: str, repo: str, path: str, 
                                  content: str, message: str, 
                                  sha: Optional[str] = None, 
                                  branch: str = "main") -> Dict[str, Any]:
        """파일 생성 또는 수정"""
        # 내용을 Base64로 인코딩
        encoded_content = base64.b64encode(content.encode("utf-8")).decode("utf-8")
        
        data = {
            "message": message,
            "content": encoded_content,
            "branch": branch
        }
        
        # 파일 수정인 경우 SHA 필요
        if sha:
            data["sha"] = sha
        
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        response = await self.client.put(url, json=data)
        response.raise_for_status()
        return response.json()
    
    async def delete_file(self, owner: str, repo: str, path: str, 
                        message: str, sha: str, branch: str = "main") -> Dict[str, Any]:
        """파일 삭제"""
        data = {
            "message": message,
            "sha": sha,
            "branch": branch
        }
        
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
        response = await self.client.delete(url, json=data)
        response.raise_for_status()
        return response.json()
    
    async def create_branch(self, owner: str, repo: str, branch_name: str, 
                          from_branch: str = "main") -> Dict[str, Any]:
        """새 브랜치 생성"""
        # 기준 브랜치의 SHA 가져오기
        ref_response = await self.client.get(
            f"{self.base_url}/repos/{owner}/{repo}/git/refs/heads/{from_branch}"
        )
        ref_response.raise_for_status()
        base_sha = ref_response.json()["object"]["sha"]
        
        # 새 브랜치 생성
        data = {
            "ref": f"refs/heads/{branch_name}",
            "sha": base_sha
        }
        
        response = await self.client.post(
            f"{self.base_url}/repos/{owner}/{repo}/git/refs", 
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    async def create_pull_request(self, owner: str, repo: str, title: str,
                                head: str, base: str = "main", 
                                body: str = "") -> Dict[str, Any]:
        """Pull Request 생성"""
        data = {
            "title": title,
            "head": head,
            "base": base,
            "body": body
        }
        
        response = await self.client.post(
            f"{self.base_url}/repos/{owner}/{repo}/pulls", 
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    async def list_pull_requests(self, owner: str, repo: str, 
                               state: str = "open") -> List[Dict[str, Any]]:
        """Pull Request 목록 조회"""
        params = {"state": state}
        response = await self.client.get(
            f"{self.base_url}/repos/{owner}/{repo}/pulls",
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    async def create_issue(self, owner: str, repo: str, title: str,
                         body: str = "", labels: List[str] = None) -> Dict[str, Any]:
        """이슈 생성"""
        data = {
            "title": title,
            "body": body
        }
        
        if labels:
            data["labels"] = labels
        
        response = await self.client.post(
            f"{self.base_url}/repos/{owner}/{repo}/issues",
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    async def list_issues(self, owner: str, repo: str, 
                        state: str = "open") -> List[Dict[str, Any]]:
        """이슈 목록 조회"""
        params = {"state": state}
        response = await self.client.get(
            f"{self.base_url}/repos/{owner}/{repo}/issues",
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    async def update_issue(self, owner: str, repo: str, issue_number: int,
                         title: Optional[str] = None, body: Optional[str] = None,
                         state: Optional[str] = None) -> Dict[str, Any]:
        """이슈 수정"""
        data = {}
        if title:
            data["title"] = title
        if body:
            data["body"] = body  
        if state:
            data["state"] = state
        
        response = await self.client.patch(
            f"{self.base_url}/repos/{owner}/{repo}/issues/{issue_number}",
            json=data
        )
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """클라이언트 종료"""
        await self.client.aclose()

# 전역 클라이언트 인스턴스
_github_client = None

async def get_github_client() -> GitHubClient:
    """GitHub 클라이언트 싱글톤 인스턴스"""
    global _github_client
    if _github_client is None:
        _github_client = GitHubClient()
    return _github_client
```

### 3. 사용자 도구 (tools/user_tools.py)
```python
from fastmcp import FastMCP
from ..github_client import get_github_client
import logging

logger = logging.getLogger(__name__)

def register_tools(mcp: FastMCP):
    """사용자 관련 도구를 MCP 서버에 등록"""
    
    @mcp.tool
    async def get_user_info() -> str:
        """현재 GitHub 사용자 정보를 조회합니다"""
        try:
            client = await get_github_client()
            user_info = await client.get_user_info()
            
            return f"""✅ GitHub 사용자 정보:
- 사용자명: {user_info['login']}
- 이름: {user_info.get('name', 'N/A')}
- 이메일: {user_info.get('email', 'N/A')}
- 공개 저장소: {user_info['public_repos']}개
- 팔로워: {user_info['followers']}명
- 팔로잉: {user_info['following']}명
- 가입일: {user_info['created_at']}
- 프로필: {user_info['html_url']}"""
            
        except Exception as e:
            logger.error(f"사용자 정보 조회 실패: {e}")
            return f"❌ 사용자 정보 조회 실패: {str(e)}"
    
    @mcp.tool
    async def get_user_repos(username: str = "", type: str = "all", per_page: int = 10) -> str:
        """사용자의 GitHub 리포지토리 목록을 조회합니다
        
        Args:
            username: 조회할 사용자명 (빈 문자열이면 현재 사용자)
            type: 저장소 타입 (all, owner, member)
            per_page: 페이지당 결과 수 (최대 100)
        """
        try:
            client = await get_github_client()
            repos = await client.get_user_repos(
                username=username if username else None,
                type=type,
                per_page=min(per_page, 100)
            )
            
            if not repos:
                return "📂 리포지토리가 없습니다."
            
            result = f"📂 GitHub 리포지토리 목록 ({len(repos)}개):\n\n"
            
            for repo in repos:
                visibility = "🔒 Private" if repo['private'] else "🌍 Public"
                stars = f"⭐ {repo['stargazers_count']}" if repo['stargazers_count'] > 0 else ""
                language = f"📝 {repo['language']}" if repo['language'] else ""
                
                result += f"""**{repo['name']}** {visibility} {stars} {language}
- 설명: {repo.get('description', 'N/A')}
- URL: {repo['html_url']}
- 생성일: {repo['created_at'][:10]}
- 마지막 업데이트: {repo['updated_at'][:10]}

"""
            
            return result
            
        except Exception as e:
            logger.error(f"리포지토리 목록 조회 실패: {e}")
            return f"❌ 리포지토리 목록 조회 실패: {str(e)}"
    
    logger.info("사용자 관련 도구가 등록되었습니다")
```

### 4. 리포지토리 도구 (tools/repo_tools.py)
```python
from fastmcp import FastMCP
from ..github_client import get_github_client
import logging

logger = logging.getLogger(__name__)

def register_tools(mcp: FastMCP):
    """리포지토리 관련 도구를 MCP 서버에 등록"""
    
    @mcp.tool
    async def create_repository(name: str, description: str = "", 
                              private: bool = False, auto_init: bool = True) -> str:
        """새로운 GitHub 리포지토리를 생성합니다
        
        Args:
            name: 리포지토리 이름
            description: 리포지토리 설명
            private: 비공개 리포지토리 여부
            auto_init: README.md 자동 생성 여부
        """
        try:
            client = await get_github_client()
            repo = await client.create_repository(
                name=name,
                description=description,
                private=private,
                auto_init=auto_init
            )
            
            visibility = "비공개" if repo['private'] else "공개"
            
            return f"""✅ 리포지토리 생성 완료!
- 이름: {repo['name']}
- 설명: {repo.get('description', 'N/A')}  
- 타입: {visibility}
- URL: {repo['html_url']}
- Clone URL: {repo['clone_url']}"""
            
        except Exception as e:
            logger.error(f"리포지토리 생성 실패: {e}")
            return f"❌ 리포지토리 생성 실패: {str(e)}"
    
    @mcp.tool
    async def get_repository_info(owner: str, repo: str) -> str:
        """리포지토리 상세 정보를 조회합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
        """
        try:
            client = await get_github_client()
            repo_info = await client.get_repository_info(owner, repo)
            
            visibility = "🔒 비공개" if repo_info['private'] else "🌍 공개"
            stars = repo_info['stargazers_count']
            forks = repo_info['forks_count']
            issues = repo_info['open_issues_count']
            
            return f"""📂 {repo_info['full_name']} {visibility}
            
**기본 정보:**
- 설명: {repo_info.get('description', 'N/A')}
- 주 언어: {repo_info.get('language', 'N/A')}
- 크기: {repo_info['size']} KB
- 기본 브랜치: {repo_info['default_branch']}

**통계:**
- ⭐ 스타: {stars}개
- 🍴 포크: {forks}개  
- 🐛 열린 이슈: {issues}개

**날짜:**
- 생성일: {repo_info['created_at']}
- 마지막 업데이트: {repo_info['updated_at']}

**URLs:**
- 리포지토리: {repo_info['html_url']}
- Clone: {repo_info['clone_url']}"""
            
        except Exception as e:
            logger.error(f"리포지토리 정보 조회 실패: {e}")
            return f"❌ 리포지토리 정보 조회 실패: {str(e)}"
    
    @mcp.tool
    async def list_repository_contents(owner: str, repo: str, path: str = "") -> str:
        """리포지토리의 파일 및 폴더 목록을 조회합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            path: 조회할 경로 (비어있으면 루트)
        """
        try:
            client = await get_github_client()
            contents = await client.get_repository_contents(owner, repo, path)
            
            if not isinstance(contents, list):
                # 단일 파일인 경우
                return f"📄 파일: {contents['name']} ({contents['size']} bytes)"
            
            if not contents:
                return "📂 빈 폴더입니다."
            
            result = f"📂 {owner}/{repo}/{path or '(루트)'} 내용:\n\n"
            
            # 폴더와 파일 분리
            folders = [item for item in contents if item['type'] == 'dir']
            files = [item for item in contents if item['type'] == 'file']
            
            # 폴더 먼저 표시
            for folder in folders:
                result += f"📁 {folder['name']}/\n"
            
            # 파일 표시
            for file in files:
                size = f"({file['size']} bytes)" if file['size'] < 1024 else f"({file['size']//1024} KB)"
                result += f"📄 {file['name']} {size}\n"
            
            result += f"\n총 {len(folders)}개 폴더, {len(files)}개 파일"
            
            return result
            
        except Exception as e:
            logger.error(f"리포지토리 내용 조회 실패: {e}")
            return f"❌ 리포지토리 내용 조회 실패: {str(e)}"
    
    @mcp.tool
    async def create_branch(owner: str, repo: str, branch_name: str, 
                          from_branch: str = "main") -> str:
        """새로운 브랜치를 생성합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            branch_name: 새 브랜치 이름
            from_branch: 기준 브랜치 (기본값: main)
        """
        try:
            client = await get_github_client()
            branch = await client.create_branch(owner, repo, branch_name, from_branch)
            
            return f"""✅ 브랜치 생성 완료!
- 브랜치명: {branch_name}
- 기준 브랜치: {from_branch}
- SHA: {branch['object']['sha'][:8]}
- URL: {branch['url']}"""
            
        except Exception as e:
            logger.error(f"브랜치 생성 실패: {e}")
            return f"❌ 브랜치 생성 실패: {str(e)}"
    
    logger.info("리포지토리 관련 도구가 등록되었습니다")
```

### 5. 파일 도구 (tools/file_tools.py)
```python
from fastmcp import FastMCP
from ..github_client import get_github_client
import logging

logger = logging.getLogger(__name__)

def register_tools(mcp: FastMCP):
    """파일 관련 도구를 MCP 서버에 등록"""
    
    @mcp.tool
    async def get_file_content(owner: str, repo: str, path: str) -> str:
        """리포지토리의 파일 내용을 조회합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            path: 파일 경로
        """
        try:
            client = await get_github_client()
            file_data = await client.get_file_content(owner, repo, path)
            
            content = file_data.get('decoded_content', 'Binary file - cannot display')
            size = file_data['size']
            
            return f"""📄 {path}
            
**파일 정보:**
- 크기: {size} bytes
- SHA: {file_data['sha'][:8]}
- 인코딩: {file_data.get('encoding', 'N/A')}

**내용:**
```
{content}
```"""
            
        except Exception as e:
            logger.error(f"파일 내용 조회 실패: {e}")
            return f"❌ 파일 내용 조회 실패: {str(e)}"
    
    @mcp.tool
    async def create_file(owner: str, repo: str, path: str, content: str, 
                        message: str, branch: str = "main") -> str:
        """새 파일을 생성합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            path: 생성할 파일 경로
            content: 파일 내용
            message: 커밋 메시지
            branch: 대상 브랜치
        """
        try:
            client = await get_github_client()
            result = await client.create_or_update_file(
                owner, repo, path, content, message, sha=None, branch=branch
            )
            
            return f"""✅ 파일 생성 완료!
- 파일: {path}
- 브랜치: {branch}
- 커밋 메시지: {message}
- 커밋 SHA: {result['commit']['sha'][:8]}
- 파일 URL: {result['content']['html_url']}"""
            
        except Exception as e:
            logger.error(f"파일 생성 실패: {e}")
            return f"❌ 파일 생성 실패: {str(e)}"
    
    @mcp.tool
    async def update_file(owner: str, repo: str, path: str, content: str, 
                        message: str, branch: str = "main") -> str:
        """기존 파일을 수정합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            path: 수정할 파일 경로
            content: 새 파일 내용
            message: 커밋 메시지
            branch: 대상 브랜치
        """
        try:
            client = await get_github_client()
            
            # 기존 파일 정보 조회 (SHA 필요)
            file_data = await client.get_file_content(owner, repo, path)
            sha = file_data['sha']
            
            result = await client.create_or_update_file(
                owner, repo, path, content, message, sha=sha, branch=branch
            )
            
            return f"""✅ 파일 수정 완료!
- 파일: {path}
- 브랜치: {branch}
- 커밋 메시지: {message}
- 커밋 SHA: {result['commit']['sha'][:8]}
- 파일 URL: {result['content']['html_url']}"""
            
        except Exception as e:
            logger.error(f"파일 수정 실패: {e}")
            return f"❌ 파일 수정 실패: {str(e)}"
    
    @mcp.tool
    async def delete_file(owner: str, repo: str, path: str, message: str, 
                        branch: str = "main") -> str:
        """파일을 삭제합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            path: 삭제할 파일 경로
            message: 커밋 메시지
            branch: 대상 브랜치
        """
        try:
            client = await get_github_client()
            
            # 기존 파일 정보 조회 (SHA 필요)
            file_data = await client.get_file_content(owner, repo, path)
            sha = file_data['sha']
            
            result = await client.delete_file(owner, repo, path, message, sha, branch)
            
            return f"""✅ 파일 삭제 완료!
- 파일: {path}
- 브랜치: {branch}
- 커밋 메시지: {message}
- 커밋 SHA: {result['commit']['sha'][:8]}"""
            
        except Exception as e:
            logger.error(f"파일 삭제 실패: {e}")
            return f"❌ 파일 삭제 실패: {str(e)}"
    
    logger.info("파일 관련 도구가 등록되었습니다")
```

### 6. Pull Request 도구 (tools/pr_tools.py)
```python
from fastmcp import FastMCP
from ..github_client import get_github_client
import logging

logger = logging.getLogger(__name__)

def register_tools(mcp: FastMCP):
    """Pull Request 관련 도구를 MCP 서버에 등록"""
    
    @mcp.tool
    async def create_pull_request(owner: str, repo: str, title: str,
                                head: str, base: str = "main", body: str = "") -> str:
        """새로운 Pull Request를 생성합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            title: PR 제목
            head: 머지할 브랜치
            base: 타겟 브랜치 (기본값: main)
            body: PR 설명
        """
        try:
            client = await get_github_client()
            pr = await client.create_pull_request(owner, repo, title, head, base, body)
            
            return f"""✅ Pull Request 생성 완료!
- 제목: {pr['title']}
- 번호: #{pr['number']}
- 상태: {pr['state']}
- 브랜치: {head} → {base}
- 작성자: {pr['user']['login']}
- URL: {pr['html_url']}

**설명:**
{pr.get('body', 'N/A')}"""
            
        except Exception as e:
            logger.error(f"Pull Request 생성 실패: {e}")
            return f"❌ Pull Request 생성 실패: {str(e)}"
    
    @mcp.tool
    async def list_pull_requests(owner: str, repo: str, state: str = "open") -> str:
        """Pull Request 목록을 조회합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            state: PR 상태 (open, closed, all)
        """
        try:
            client = await get_github_client()
            prs = await client.list_pull_requests(owner, repo, state)
            
            if not prs:
                return f"📋 {state} 상태의 Pull Request가 없습니다."
            
            result = f"📋 Pull Request 목록 ({state}) - {len(prs)}개:\n\n"
            
            for pr in prs:
                status_emoji = "🟢" if pr['state'] == 'open' else "🔴"
                
                result += f"""{status_emoji} **#{pr['number']} {pr['title']}**
- 상태: {pr['state']}
- 브랜치: {pr['head']['ref']} → {pr['base']['ref']}
- 작성자: {pr['user']['login']}
- 생성일: {pr['created_at'][:10]}
- URL: {pr['html_url']}

"""
            
            return result
            
        except Exception as e:
            logger.error(f"Pull Request 목록 조회 실패: {e}")
            return f"❌ Pull Request 목록 조회 실패: {str(e)}"
    
    logger.info("Pull Request 관련 도구가 등록되었습니다")
```

### 7. 이슈 도구 (tools/issue_tools.py)
```python
from fastmcp import FastMCP
from ..github_client import get_github_client
from typing import List
import logging

logger = logging.getLogger(__name__)

def register_tools(mcp: FastMCP):
    """이슈 관련 도구를 MCP 서버에 등록"""
    
    @mcp.tool
    async def create_issue(owner: str, repo: str, title: str,
                         body: str = "", labels: str = "") -> str:
        """새로운 이슈를 생성합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            title: 이슈 제목
            body: 이슈 내용
            labels: 라벨 (쉼표로 구분)
        """
        try:
            client = await get_github_client()
            
            # 라벨 처리
            label_list = [label.strip() for label in labels.split(",")] if labels else None
            
            issue = await client.create_issue(owner, repo, title, body, label_list)
            
            labels_text = ", ".join([label['name'] for label in issue.get('labels', [])])
            
            return f"""✅ 이슈 생성 완료!
- 제목: {issue['title']}
- 번호: #{issue['number']}
- 상태: {issue['state']}
- 작성자: {issue['user']['login']}
- 라벨: {labels_text or 'N/A'}
- URL: {issue['html_url']}

**내용:**
{issue.get('body', 'N/A')}"""
            
        except Exception as e:
            logger.error(f"이슈 생성 실패: {e}")
            return f"❌ 이슈 생성 실패: {str(e)}"
    
    @mcp.tool
    async def list_issues(owner: str, repo: str, state: str = "open") -> str:
        """이슈 목록을 조회합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            state: 이슈 상태 (open, closed, all)
        """
        try:
            client = await get_github_client()
            issues = await client.list_issues(owner, repo, state)
            
            if not issues:
                return f"📝 {state} 상태의 이슈가 없습니다."
            
            result = f"📝 이슈 목록 ({state}) - {len(issues)}개:\n\n"
            
            for issue in issues:
                # Pull Request는 제외 (GitHub API에서 이슈로 취급됨)
                if 'pull_request' in issue:
                    continue
                
                status_emoji = "🟢" if issue['state'] == 'open' else "🔴"
                labels = ", ".join([label['name'] for label in issue.get('labels', [])])
                
                result += f"""{status_emoji} **#{issue['number']} {issue['title']}**
- 상태: {issue['state']}
- 작성자: {issue['user']['login']}
- 라벨: {labels or 'N/A'}
- 생성일: {issue['created_at'][:10]}
- URL: {issue['html_url']}

"""
            
            return result
            
        except Exception as e:
            logger.error(f"이슈 목록 조회 실패: {e}")
            return f"❌ 이슈 목록 조회 실패: {str(e)}"
    
    @mcp.tool
    async def update_issue(owner: str, repo: str, issue_number: int,
                         title: str = "", body: str = "", state: str = "") -> str:
        """이슈를 수정합니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            issue_number: 이슈 번호
            title: 새 제목 (빈 문자열이면 변경 안 함)
            body: 새 내용 (빈 문자열이면 변경 안 함)
            state: 새 상태 (open/closed, 빈 문자열이면 변경 안 함)
        """
        try:
            client = await get_github_client()
            
            issue = await client.update_issue(
                owner, repo, issue_number,
                title=title if title else None,
                body=body if body else None, 
                state=state if state else None
            )
            
            return f"""✅ 이슈 수정 완료!
- 번호: #{issue['number']}
- 제목: {issue['title']}
- 상태: {issue['state']}
- URL: {issue['html_url']}"""
            
        except Exception as e:
            logger.error(f"이슈 수정 실패: {e}")
            return f"❌ 이슈 수정 실패: {str(e)}"
    
    @mcp.tool
    async def close_issue(owner: str, repo: str, issue_number: int) -> str:
        """이슈를 닫습니다
        
        Args:
            owner: 리포지토리 소유자
            repo: 리포지토리 이름
            issue_number: 이슈 번호
        """
        try:
            client = await get_github_client()
            
            issue = await client.update_issue(owner, repo, issue_number, state="closed")
            
            return f"""✅ 이슈 종료 완료!
- 번호: #{issue['number']}
- 제목: {issue['title']}
- 상태: {issue['state']}
- URL: {issue['html_url']}"""
            
        except Exception as e:
            logger.error(f"이슈 종료 실패: {e}")
            return f"❌ 이슈 종료 실패: {str(e)}"
    
    logger.info("이슈 관련 도구가 등록되었습니다")
```

### 8. 설정 관리 (config.py)
```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # GitHub 설정
    GITHUB_TOKEN: str
    
    # 서버 설정
    LOG_LEVEL: str = "INFO"
    
    # HTTP 모드 설정
    HTTP_HOST: str = "0.0.0.0"
    HTTP_PORT: int = 8080
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

def get_settings() -> Settings:
    return Settings()
```

### 9. 실행 스크립트들

#### stdio 모드 실행 (run_stdio.py)
```python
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
```

#### HTTP 모드 실행 (run_http.py)  
```python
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
```

## 구현 단계별 가이드

### Phase 1: 환경 설정 (30분)
1. **프로젝트 초기화**
   ```bash
   mkdir github-mcp-server
   cd github-mcp-server
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

2. **의존성 설치**
   ```bash
   pip install fastmcp httpx GitPython pydantic python-dotenv uvicorn
   pip freeze > requirements.txt
   ```

3. **GitHub Token 권한 설정**
   - GitHub → Settings → Developer settings → Personal access tokens
   - **필요한 권한**: `repo` (전체 리포지토리 액세스), `read:user` (사용자 정보 읽기)
   - 만료일 설정 권장 (90일 등)

3. **환경변수 설정**
   ```bash
   # .env 파일 생성
   GITHUB_TOKEN=ghp_your_github_personal_access_token_here
   LOG_LEVEL=INFO
   HTTP_HOST=0.0.0.0
   HTTP_PORT=8080
   ```

### Phase 2: 기본 구조 구현 (1시간)
1. **프로젝트 구조 생성**
   ```bash
   mkdir -p src/github_mcp_server/tools
   touch src/github_mcp_server/__init__.py
   touch src/github_mcp_server/tools/__init__.py
   ```

2. **설정 및 GitHub 클라이언트 구현**
   - config.py 작성
   - github_client.py 작성  
   - 기본 연결 테스트

### Phase 3: 도구 구현 (3시간)
1. **사용자 도구** (30분)
   - get_user_info
   - get_user_repos

2. **리포지토리 도구** (45분)
   - create_repository
   - get_repository_info
   - list_repository_contents
   - create_branch

3. **파일 도구** (45분)
   - get_file_content
   - create_file
   - update_file
   - delete_file

4. **PR 도구** (30분)
   - create_pull_request
   - list_pull_requests

5. **이슈 도구** (30분)
   - create_issue
   - list_issues
   - update_issue
   - close_issue

### Phase 4: 서버 통합 (1시간)
1. **FastMCP 서버 구성**
   - server.py 작성
   - 모든 도구 등록
   - 리소스 추가

2. **실행 스크립트 작성**
   - run_stdio.py
   - run_http.py

### Phase 5: 테스트 및 검증 (1시간)
1. **stdio 모드 테스트**
   ```bash
   python run_stdio.py
   # JSON-RPC 요청으로 테스트
   {"jsonrpc": "2.0", "method": "tools/list", "id": 1}
   ```

2. **HTTP 모드 테스트**
   ```bash
   python run_http.py
   # 브라우저에서 http://localhost:8080 접속
   # curl로 API 테스트
   ```

## 사용 방법

### 1. stdio 모드 (Claude/Cursor용)
```bash
# 서버 실행
python run_stdio.py

# MCP 클라이언트에서 설정:
{
  "mcpServers": {
    "github-mcp-server": {
      "command": "python",
      "args": ["run_stdio.py"],
      "cwd": "/path/to/github-mcp-server",
      "env": {
        "GITHUB_TOKEN": "ghp_..."
      }
    }
  }
}
```

### 2. HTTP 모드 (웹 API용)
```bash
# 서버 실행
python run_http.py

# HTTP API 호출 예시
curl -X POST "http://localhost:8080/mcp" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "get_user_info",
      "arguments": {}
    },
    "id": 1
  }'
```

### 3. 실제 사용 예시
```bash
# 리포지토리 생성
curl -X POST "http://localhost:8080/mcp" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "create_repository",
      "arguments": {
        "name": "my-awesome-project",
        "description": "새로운 프로젝트입니다",
        "private": false
      }
    },
    "id": 1
  }'

# 파일 생성
curl -X POST "http://localhost:8080/mcp" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "params": {
      "name": "create_file",
      "arguments": {
        "owner": "username",
        "repo": "my-awesome-project",
        "path": "README.md",
        "content": "# My Awesome Project\n\nThis is a great project!",
        "message": "Add initial README"
      }
    },
    "id": 1
  }'
```

## 중요 구현 포인트

### 1. 이중 통신 지원
```python
# FastMCP는 기본적으로 stdio와 HTTP를 모두 지원
def run_stdio():
    mcp.run(transport="stdio")  # Claude/Cursor용

def run_http(host="0.0.0.0", port=8080):
    mcp.run(transport="http", host=host, port=port)  # 웹 API용
```

### 2. GitHub API 인증
```python
# Personal Access Token 사용
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github.v3+json"
}
```

### 3. 에러 처리 및 사용자 친화적 메시지
```python
try:
    # GitHub API 호출
    result = await client.create_repository(...)
    return f"✅ 리포지토리 생성 완료! URL: {result['html_url']}"
except Exception as e:
    return f"❌ 리포지토리 생성 실패: {str(e)}"
```

## 확장 가능성
- **Webhook 지원**: GitHub 이벤트 자동 처리
- **Git 히스토리**: 커밋 히스토리, 브랜치 비교 기능
- **고급 검색**: 코드 검색, 이슈/PR 필터링
- **통계 및 분석**: 기여도, 활동 통계
- **템플릿 지원**: 프로젝트 템플릿으로 리포지토리 생성
- **배치 작업**: 여러 리포지토리 동시 작업

## 보안 고려사항
1. **Token 관리**: 환경변수로만 관리, 절대 하드코딩 금지
2. **권한 제한**: 필요한 최소 권한만 부여  
3. **Rate Limiting**: GitHub API 제한 준수
4. **로깅**: 민감정보 제외한 작업 로그
5. **검증**: 사용자 입력 검증 및 SQL Injection 방지