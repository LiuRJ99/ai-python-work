"""天气服务模块"""
import logging
import requests
from app.utils.constants import CITY_CODES

class WeatherService:
    """Weather service to get weather information for a city"""
    
    @staticmethod
    def get_weather(location: str) -> str:
        """
        获取指定城市的天气信息
        
        Args:
            location: 城市名称或城市代码
            
        Returns:
            天气信息字符串
        """
        logging.info(f"查询天气信息: {location}")
        
        # Check if location is a city code, otherwise convert from city name
        city_code = location
        original_location = location
        
        if not location.startswith('101') or len(location) != 9:
            # Find city code from our mapping
            city_code = CITY_CODES.get(location, None)
            
            # If not found, try fuzzy match
            if city_code is None:
                for city_name, code in CITY_CODES.items():
                    if location in city_name or city_name in location:
                        city_code = code
                        logging.info(f"模糊匹配城市: {original_location} -> {city_name} (代码: {city_code})")
                        break
        
        if city_code is None:
            logging.warning(f"无法找到对应城市的天气信息: {original_location}")
            return "无法找到对应城市的天气信息，请确认城市名称是否正确"
        
        logging.info(f"找到城市代码: {original_location} -> {city_code}")
        
        # Call weather API
        url = f"http://t.weather.sojson.com/api/weather/city/{city_code}"
        
        try:
            logging.info(f"调用天气API: {url}")
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 200:
                    # Extract relevant weather information
                    city_info = data.get('cityInfo', {})
                    data_today = data.get('data', {})
                    
                    weather_summary = (
                        f"城市：{city_info.get('city', '未知')}\n"
                        f"温度：{data_today.get('wendu', '未知')}°C\n"
                        f"湿度：{data_today.get('shidu', '未知')}\n"
                        f"PM2.5：{data_today.get('pm25', '未知')}\n"
                        f"空气质量：{data_today.get('quality', '未知')}"
                    )
                    logging.info(f"成功获取天气信息: {city_info.get('city', '未知')}")
                    return weather_summary
                else:
                    logging.warning(f"获取天气数据失败，状态码: {data.get('status')}")
                    return "获取天气数据失败"
            else:
                logging.warning(f"获取天气API响应失败，状态码: {response.status_code}")
                return "获取天气失败 当前天气未知"
        except Exception as e:
            logging.error(f"获取天气时发生错误: {str(e)}", exc_info=True)
            return f"获取天气时发生错误：{str(e)}"