import re
from typing import List


def extract_phone_numbers(text: str) -> List[str]:
    """
    从文本中提取手机号码
    
    Args:
        text: 输入文本
        
    Returns:
        List[str]: 提取到的手机号码列表
    """
    # 手机号码正则表达式
    phone_pattern = r'(?:\+?86[-\s]?)?(?:1[3-9]\d{9})'
    phones = re.findall(phone_pattern, text)
    return phones


def extract_id_numbers(text: str) -> List[str]:
    """
    从文本中提取身份证号码
    
    Args:
        text: 输入文本
        
    Returns:
        List[str]: 提取到的身份证号码列表
    """
    # 18位身份证号码正则表达式
    id_pattern = r'\b[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]\b'
    ids = re.findall(id_pattern, text)
    return ids


def extract_emails(text: str) -> List[str]:
    """
    从文本中提取邮箱地址
    
    Args:
        text: 输入文本
        
    Returns:
        List[str]: 提取到的邮箱地址列表
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    return emails
