import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Settings:
    """应用配置类"""
    # OpenAI API配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_API_HOST = os.getenv("OPENAI_API_HOST", "")
    
    # 应用配置
    APP_TITLE = "AI Python Backend"
    APP_DESCRIPTION = "Backend API for AI chat application"
    
    # CORS配置
    CORS_ORIGINS = ["*"]  # 在生产环境中应该替换为具体域名
    CORS_CREDENTIALS = True
    CORS_METHODS = ["*"]
    CORS_HEADERS = ["*"]

# 创建配置实例
settings = Settings()