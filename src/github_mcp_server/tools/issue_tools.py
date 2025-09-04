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
