from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Optional


class Settings(BaseSettings):
    """GitHub MCP Server 설정"""
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )
    
    # GitHub 설정
    GITHUB_TOKEN: str
    
    # 서버 설정
    LOG_LEVEL: str = "INFO"
    
    # HTTP 모드 설정
    HTTP_HOST: str = "0.0.0.0"
    HTTP_PORT: int = 8080


def get_settings() -> Settings:
    """설정 인스턴스를 반환합니다"""
    return Settings()
