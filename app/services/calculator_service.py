"""计算器服务模块"""
import logging
from typing import Union

class CalculatorService:
    """Calculator service to perform basic math operations"""
    
    @staticmethod
    def calculate(num1: float, num2: float, operator: str) -> str:
        """
        执行基本数学运算
        
        Args:
            num1: 第一个数字
            num2: 第二个数字
            operator: 运算符 (+, -, *, /, add, subtract, multiply, divide)
            
        Returns:
            运算结果字符串
        """
        logging.info(f"执行计算: {num1} {operator} {num2}")
        try:
            if operator.lower() in ['add', '+']:
                result = num1 + num2
            elif operator.lower() in ['subtract', '-']:
                result = num1 - num2
            elif operator.lower() in ['multiply', '*']:
                result = num1 * num2
            elif operator.lower() in ['divide', '/']:
                if num2 == 0:
                    logging.warning(f"尝试进行除零操作: {num1} / {num2}")
                    return "错误：除数不能为零"
                result = num1 / num2
            else:
                logging.warning(f"不支持的操作符: {operator}")
                return f"错误：不支持的操作符。支持的操作：add(+), subtract(-), multiply(*), divide(/)"
            
            logging.info(f"计算完成: {num1} {operator} {num2} = {result}")
            return f"{num1} {operator} {num2} = {result:.2f}"
        except Exception as e:
            logging.error(f"计算错误: {num1} {operator} {num2}, 错误: {str(e)}", exc_info=True)
            return f"计算错误：{str(e)}"