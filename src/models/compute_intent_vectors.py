"""
基于 BGE (BAAI/bge-small-zh-v1.5) 模型的文本相似度查找器
"""

import sys
import os
import json

# 添加项目根目录到模块搜索路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class BGESimilarityFinder:
    def __init__(self, model_path=None, centroids_path=None):
        """
        初始化BGE文本相似度查找器

        Args:
            model_path: 模型路径，默认为环境变量 BGE_MODEL_PATH 或默认路径
            centroids_path: 中心向量文件路径，默认为 data/category_centroids.json
        """
        if model_path is None:
            # 使用当前目录下的models-local目录
            default_model_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..",
                "..",
                "models-local",
                "bge-small-zh-v1.5",
            )
            model_path = os.getenv("BGE_MODEL_PATH", default_model_path)

        if centroids_path is None:
            centroids_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "..",
                "data",
                "category_centroids.json",
            )

        self.model_path = model_path
        self.centroids_path = centroids_path

        print(f"正在加载 BGE 模型: {self.model_path}")
        print(f"模型路径是否存在: {os.path.exists(self.model_path)}")
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            print("Tokenizer加载成功")
            self.model = AutoModel.from_pretrained(model_path)
            print("模型加载成功")

            # 将模型设置为评估模式
            self.model.eval()

            # 使用CPU设备，如果需要GPU可以修改为 "cuda"
            self.device = torch.device("cpu")
            self.model.to(self.device)
            print("模型初始化完成")

        except Exception as e:
            print(f"BGE模型加载失败: {e}")
            print(f"请检查模型路径是否正确: {self.model_path}")
            print("请确保已安装 transformers 库并连接网络以下载模型")
            raise

        # 加载中心向量
        self.category_centroids = self._load_centroids()
        # 提取分类标签和对应的向量
        self.category_labels = list(self.category_centroids.keys())
        self.centroid_vectors = np.array(list(self.category_centroids.values()))

    def _load_centroids(self):
        """
        加载中心向量文件
        """
        print(f"正在加载中心向量: {self.centroids_path}")
        try:
            with open(self.centroids_path, "r", encoding="utf-8") as f:
                centroids = json.load(f)
            print(f"成功加载 {len(centroids)} 个分类的中心向量")
            return centroids
        except Exception as e:
            print(f"加载中心向量失败: {str(e)}")
            raise

    def _mean_pooling(self, last_hidden_states, attention_mask):
        """
        对隐藏状态进行平均池化
        """
        masked_embeddings = (
            last_hidden_states
            * attention_mask.unsqueeze(-1).expand(last_hidden_states.size()).float()
        )
        summed = torch.sum(masked_embeddings, 1)
        counts = torch.clamp(attention_mask.sum(1), min=1e-9)
        return summed / counts

    def find_most_similar_category(self, input_text, threshold=0.65):
        """
        查找与输入文本最相似的分类

        Args:
            input_text: 输入的文本
            threshold: 相似度阈值，低于此值则返回unknown

        Returns:
            dict: 包含最相似分类、相似度分数的信息
        """
        try:
            # 对输入文本进行编码
            encoded_input = self.tokenizer(
                input_text,
                padding=True,
                truncation=True,
                return_tensors="pt",
                max_length=512,
            ).to(self.device)

            # 获取输入文本的向量
            with torch.no_grad():
                model_output = self.model(**encoded_input)

                # 获取句子嵌入
                input_embeddings = self._mean_pooling(
                    model_output.last_hidden_state, encoded_input["attention_mask"]
                )

                # 归一化嵌入向量
                input_embeddings = torch.nn.functional.normalize(
                    input_embeddings, p=2, dim=1
                )

                # 转换为numpy数组
                input_vector_np = input_embeddings.cpu().numpy()[0]

            # 计算与每个分类中心向量的相似度
            similarities = []
            for i, centroid_vector in enumerate(self.centroid_vectors):
                # 使用余弦相似度计算
                similarity = cosine_similarity([input_vector_np], [centroid_vector])[0][
                    0
                ]
                similarities.append(similarity)

            # 找到最大相似度的索引
            max_score_idx = int(np.argmax(similarities))
            max_score = float(similarities[max_score_idx])
            matched_category = self.category_labels[max_score_idx]

            # 检查是否超过阈值
            if max_score < threshold:
                matched_category = "Unknown"

            # 构造返回结果
            return {
                "input_text": input_text,
                "matched_category": matched_category,
                "similarity_score": max_score,
                "all_similarities": {
                    label: float(score)
                    for label, score in zip(self.category_labels, similarities)
                },
            }
        except Exception as e:
            print(f"查找相似分类时发生错误: {str(e)}")
            return None


def demo_bge_similarity():
    """
    演示BGE相似度查找功能
    """
    print(f"\n演示BGE相似度查找功能:")
    print("=" * 60)

    # 创建BGESimilarityFinder实例
    finder = BGESimilarityFinder()

    # 测试几个不同的输入文本
    test_texts = [
        "我想注销我的信用卡账户",
        "我的新卡到了，怎么激活",
        "我的卡丢了，需要挂失",
        "我想把账单分成几期还款",
        "今天天气怎么样",
        "我想查询一下余额",
    ]

    for text in test_texts:
        print(f"\n查找与 '{text}' 最相似的分类...")
        result = finder.find_most_similar_category(text)

        if result:
            print(f"输入文本: {result['input_text']}")
            print(f"匹配分类: {result['matched_category']}")
            print(f"相似度分数: {result['similarity_score']:.4f}")
            print("各分类相似度:")
            for category, score in result["all_similarities"].items():
                print(f"  {category}: {score:.4f}")
        else:
            print("查找失败")


if __name__ == "__main__":
    demo_bge_similarity()
