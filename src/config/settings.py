try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings

from typing import Optional
import os


class Settings(BaseSettings):
    """应用配置设置"""
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # 模型配置
    BGE_MODEL_PATH: str = "./models-local/bge-small-zh-v1.5"
    EMOTION_MODEL_PATH: str = "./models-local/structbert-emotion"
    
    # 数据配置
    CATEGORY_CENTROIDS_PATH: str = "./data/category_centroids.json"
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()