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
