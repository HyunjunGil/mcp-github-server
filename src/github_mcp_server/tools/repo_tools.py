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
