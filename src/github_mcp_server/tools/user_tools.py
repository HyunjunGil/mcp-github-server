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
