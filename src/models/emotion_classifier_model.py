from typing import List, Dict, Union
import logging
import torch
import os
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmotionClassifierPipeline:
    """
    封装了StructBERT中文情绪分类模型的pipeline
    使用HuggingFace transformers实现，使其他模块可以方便地调用模型功能
    """

    def __init__(self, model_path: str = None):
        """
        初始化情绪分类器

        Args:
            model_path: 模型路径，默认为当前目录下的models-local/structbert-emotion
        """
        if model_path is None:
            # 使用当前目录下的models-local目录
            model_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..",
                "..",
                "models-local",
                "structbert-emotion",
            )
        self.model_path = model_path
        self.classifier_model = None
        self.classifier_tokenizer = None
        self.id2label = {
            0: "恐惧",
            1: "愤怒",
            2: "厌恶",
            3: "喜好",
            4: "悲伤",
            5: "高兴",
            6: "惊讶",
        }
        logger.info(f"初始化情绪分类器，模型路径: {self.model_path}")

    def _initialize_model(self):
        """
        初始化模型和tokenizer
        """
        if self.classifier_model is None or self.classifier_tokenizer is None:
            logger.info("正在初始化模型...")
            logger.info(f"模型路径: {self.model_path}")
            logger.info(f"模型路径是否存在: {os.path.exists(self.model_path)}")

            try:
                # 加载本地模型和tokenizer
                self.classifier_tokenizer = AutoTokenizer.from_pretrained(
                    self.model_path
                )
                logger.info("Tokenizer加载成功")
                self.classifier_model = (
                    AutoModelForSequenceClassification.from_pretrained(self.model_path)
                )
                logger.info("模型加载成功")
                logger.info("模型初始化完成")
            except Exception as e:
                logger.error(f"模型初始化失败: {str(e)}")
                logger.error(f"请检查模型路径是否正确: {self.model_path}")
                raise

    def predict(self, text: str) -> List[Dict[str, Union[str, float]]]:
        """
        对输入文本进行情绪分类预测

        Args:
            text: 输入的文本

        Returns:
            包含情绪类别和置信度的列表，按置信度降序排列
        """
        if not text or not isinstance(text, str):
            raise ValueError("输入文本必须是非空字符串")

        self._initialize_model()
        # 显式检查tokenizer是否已初始化
        if self.classifier_tokenizer is None:
            raise RuntimeError("Tokenizer未成功初始化，请检查模型路径")

        if self.classifier_model is None:
            raise RuntimeError("模型未成功初始化，请检查模型路径")

        try:
            # 编码输入文本
            inputs = self.classifier_tokenizer(
                text, return_tensors="pt", padding=True, truncation=True, max_length=512
            )

            # 进行预测
            with torch.no_grad():
                outputs = self.classifier_model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)

            # 获取每个类别的概率
            scores = predictions[0].tolist()
            label_scores = [
                {"label": self.id2label[i], "score": round(scores[i], 4)}
                for i in range(len(self.id2label))
            ]

            # 按分数排序
            label_scores.sort(key=lambda x: x["score"], reverse=True)

            return label_scores
        except Exception as e:
            logger.error(f"模型预测出错: {str(e)}")
            raise

    def batch_predict(
        self, texts: List[str]
    ) -> List[List[Dict[str, Union[str, float]]]]:
        """
        批量预测文本情绪

        Args:
            texts: 输入文本列表

        Returns:
            每个文本的情绪预测结果列表
        """
        results = []
        for text in texts:
            results.append(self.predict(text))
        return results


# 全局共享的分类器实例
_classifier_instance = None


def get_emotion_classifier(
    model_path: str = None,
) -> EmotionClassifierPipeline:
    """
    获取全局共享的分类器实例

    Args:
        model_path: 模型路径，默认为当前目录下的models-local/structbert-emotion

    Returns:
        EmotionClassifierPipeline实例
    """
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = EmotionClassifierPipeline(model_path)
    return _classifier_instance


def classify_emotion(
    text: str, model_path: str = None
) -> List[Dict[str, Union[str, float]]]:
    """
    对输入文本进行情绪分类的便捷函数

    Args:
        text: 输入的文本
        model_path: 模型路径，默认为当前目录下的models-local/structbert-emotion

    Returns:
        情绪预测结果列表
    """
    classifier = get_emotion_classifier(model_path)
    return classifier.predict(text)
