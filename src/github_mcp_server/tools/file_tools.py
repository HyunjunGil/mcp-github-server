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
