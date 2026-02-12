# api/v1/routes.py
import sys
import os

# 添加src目录到路径
src_path = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, src_path)

from fastapi import APIRouter
from api.v1.schemas import (
    IntentEmotionResponse,
    IntentEmotionRequest,
    IntentEmotionResponseBody,
    ResponseHandler,
)
from core.sentiment_analyzer import analyze_sentiment
import traceback

from models.compute_intent_vectors import BGESimilarityFinder
from utils.extract_info import extract_phone_numbers, extract_id_numbers

# 全局初始化TextSimilarityFinder，避免每次请求都重新计算向量
finder = None


def get_finder():
    global finder
    if finder is None:
        try:
            finder = BGESimilarityFinder()
        except Exception as e:
            print(f"Failed to initialize TextSimilarityFinder: {e}")
            print(traceback.format_exc())
            # 模型初始化失败时返回None，而不是抛出异常
            return None
    return finder


router = APIRouter(prefix="/v1")


@router.post(
    "/user-conversation/intent-emotion-detection", response_model=IntentEmotionResponse
)
async def chat_emotions(request: IntentEmotionRequest):
    """
    情感分析接口
    接收文本消息和阈值，返回情感分析结果
    """
    try:

        emotion_result = {}
        if "emotion" in request.reqBody.modelList:
            # 调用sentiment_analyzer中的analyze_sentiment函数
            emotion_result = analyze_sentiment(
                request.reqBody.message, request.reqBody.sentimentThreshold
            )
            print(request.reqBody)

        intentResult = "Unknown"
        if "intent" in request.reqBody.modelList:
            # 使用TextSimilarityFinder查找最相似的文本
            finder_instance = get_finder()
            if finder_instance:
                try:
                    result = finder_instance.find_most_similar_category(
                        request.reqBody.message
                    )
                    if result:
                        intentResult = result["matched_category"]
                except Exception as e:
                    print(f"意图识别失败: {e}")
                    # 识别失败时使用默认值
                    intentResult = "Unknown"
            else:
                print("意图识别模型未初始化，使用默认值")
                # 模型未初始化时使用默认值
                intentResult = "Unknown"
        keyInfo = {"idNumbers": [], "phoneNumbers": []}
        if "keyInfo" in request.reqBody.modelList:
            keyInfo["idNumbers"] = extract_id_numbers(request.reqBody.message)
            keyInfo["phoneNumbers"] = extract_phone_numbers(request.reqBody.message)
        # 构造响应
        response_data = IntentEmotionResponseBody(
            success=True,
            chatId=request.reqBody.chatId,
            message=request.reqBody.message,
            sentiment=emotion_result,
            intent=intentResult or "Unknown",
            keyInfo=keyInfo,
        )
        return ResponseHandler.create_success_response(response_data)
    except Exception as e:
        print(f"Error processing request: {str(e)}")
        print(traceback.format_exc())
        # 发生错误时返回错误信息
        error_response_data = IntentEmotionResponseBody(
            success=False,
            chatId=request.reqBody.chatId,
            message=request.reqBody.message,
            sentiment={"error": str(e)},
            intent="Unknown",
            keyInfo={"idNumbers": [], "phoneNumbers": []},
        )
        return ResponseHandler.create_success_response(error_response_data)
