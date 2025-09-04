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
