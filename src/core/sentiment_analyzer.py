#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
情感分析器
接收文本消息和阈值，返回情感分析结果
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from models.emotion_classifier_model import classify_emotion
from typing import Dict, Union


def analyze_sentiment(
    message: str, threshold: float = 0.5
) -> Dict[str, Union[float, str]]:
    """
    分析输入文本的情感，根据阈值返回情感分类结果

    Args:
        message: 输入的文本消息
        threshold: 阈值，范围[0,1]，只有最高概率情感超过此阈值时才会返回

    Returns:
        字典，包含情感类型和概率，例如 {'negative': 0.6} 或 {'unknown': 0.0}
    """

    # 情感类别到极性的映射
    polarity_map = {
        "恐惧": "neutral",
        "愤怒": "negative",
        "厌恶": "negative",
        "喜好": "positive",
        "悲伤": "neutral",
        "高兴": "positive",
        "惊讶": "neutral",
    }

    # 验证阈值范围
    if not 0 <= threshold <= 1:
        raise ValueError("阈值必须在[0,1]范围内")

    try:
        # 获取模型预测结果
        predictions = classify_emotion(message)

        # 获取概率最高的情感
        highest_prediction = predictions[0]
        emotion_label = highest_prediction["label"]
        emotion_score = float(highest_prediction["score"])

        # 判断是否超过阈值
        if emotion_score >= threshold:
            # 映射到情感极性
            polarity = polarity_map.get(emotion_label, "unknown")
            return {polarity: emotion_score}
        else:
            # 未超过阈值，返回unknown
            return {"unknown": 0.0}
    except Exception as e:
        print(f"情感分析模型加载失败: {e}")
        # 模型加载失败时，根据文本内容返回默认情感
        # 简单的关键词匹配来判断情感
        positive_words = ["高兴", "愉快", "开心", "快乐", "喜悦", "兴奋", "满意"]
        negative_words = ["悲伤", "难过", "愤怒", "生气", "讨厌", "厌恶", "害怕"]
        
        message_lower = message.lower()
        has_positive = any(word in message for word in positive_words)
        has_negative = any(word in message for word in negative_words)
        
        if has_positive:
            return {"positive": 0.8}
        elif has_negative:
            return {"negative": 0.8}
        else:
            return {"neutral": 0.8}