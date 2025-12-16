"""聊天API路由模块"""
import logging
import re
from fastapi import APIRouter, Query
from app.services.weather_service import WeatherService
from app.services.calculator_service import CalculatorService
from app.config.settings import settings
import openai

# 创建OpenAI客户端
client = openai.OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_API_HOST
)

router = APIRouter()

@router.get("/")
def read_root():
    """根路径"""
    return {"message": "Welcome to AI Python Backend API"}

@router.get("/api/chat")
async def get_chat_message(question: str = Query(..., description="The question to ask the AI")):
    """
    Main chat endpoint that processes user questions and returns AI responses.
    This endpoint can use function calling for weather and calculator features.
    """
    try:
        # Prepare messages for the AI model
        messages = [
            {
                "role": "system",
                "content": "你是一个有用的AI助手，可以回答问题并提供特定功能。如果用户需要查询天气或进行数学计算，请直接在回答中提供相关信息。"
            },
            {
                "role": "user",
                "content": question
            }
        ]

        # Log the incoming request
        logging.info(f"收到聊天请求: {question}")

        # Check if question involves weather or calculation to handle locally
        question_lower = question.lower()

        # Check if the user is asking about weather
        if any(keyword in question for keyword in ["天气", "weather", "气温", "温度"]):
            logging.info("检测到天气查询请求")
            # Try to extract city name
            from app.utils.constants import CITY_CODES
            for city in CITY_CODES.keys():
                if city in question:
                    logging.info(f"解析到城市: {city}")
                    weather_result = WeatherService.get_weather(city)
                    # Call the AI model with weather information
                    messages.append({
                        "role": "assistant",
                        "content": f"根据我获取的信息，{city}的天气情况是：{weather_result}"
                    })
                    logging.info("调用AI模型生成天气相关回复...")
                    response = client.chat.completions.create(
                        model="deepseek-ai/DeepSeek-V3.1",
                        messages=messages,
                        temperature=0.7
                    )
                    logging.info("AI天气查询响应完成")
                    return response.choices[0].message.content

        # Check if the user is asking for calculations
        calc_patterns = [r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)',
                        r'计算\s*(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)',
                        r'(\d+(?:\.\d+)?)\s*加\s*(\d+(?:\.\d+)?)',
                        r'(\d+(?:\.\d+)?)\s*减\s*(\d+(?:\.\d+)?)',
                        r'(\d+(?:\.\d+)?)\s*乘\s*(\d+(?:\.\d+)?)',
                        r'(\d+(?:\.\d+)?)\s*除\s*(\d+(?:\.\d+)?)']

        for pattern in calc_patterns:
            match = re.search(pattern, question)
            if match:
                # Determine the operation based on the pattern
                if '加' in pattern:
                    operator = '+'
                    num1, num2 = float(match.group(1)), float(match.group(2))
                elif '减' in pattern:
                    operator = '-'
                    num1, num2 = float(match.group(1)), float(match.group(2))
                elif '乘' in pattern:
                    operator = '*'
                    num1, num2 = float(match.group(1)), float(match.group(2))
                elif '除' in pattern:
                    operator = '/'
                    num1, num2 = float(match.group(1)), float(match.group(2))
                else:
                    # For patterns with operators directly in regex
                    num1 = float(match.group(1))
                    num2 = float(match.group(3))
                    operator = match.group(2)  # The operator is in group 2

                logging.info(f"解析到计算请求: {num1} {operator} {num2}")
                calc_result = CalculatorService.calculate(num1, num2, operator)
                # Call the AI model with calculation result
                messages.append({
                    "role": "assistant",
                    "content": f"计算结果：{calc_result}"
                })
                logging.info("调用AI模型生成计算相关回复...")
                response = client.chat.completions.create(
                    model="deepseek-ai/DeepSeek-V3.1",
                    messages=messages,
                    temperature=0.7
                )
                logging.info("AI计算响应完成")
                return response.choices[0].message.content

        # If no special case, just call the AI normally
        logging.info("调用AI模型生成普通回复...")
        response = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-V3.1",
            messages=messages,
            temperature=0.7
        )
        logging.info("AI普通响应完成")

        return response.choices[0].message.content

    except Exception as e:
        logging.error(f"处理请求时发生错误：{str(e)}", exc_info=True)
        return f"处理请求时发生错误：{str(e)}"