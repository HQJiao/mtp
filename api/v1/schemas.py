# api/v1/schemas.py
from pydantic import BaseModel
from typing import Dict, List, Optional, Union, Any
from .baseSchema import ReqHeader,RespHeader,CommonRequest,CommonResponse
from datetime import datetime
import uuid


# 定义请求体的数据模型
class IntentEmotionRequestBody(BaseModel):
    chatId: str
    isCustomer: str = "0"
    # intentOrSentiment: str = 3 # 1意图，2情感，3意图和情感
    modelList: List = ["emotion", "intent", "keyInfo"] # 情感 意图 关键信息
    message: str  # 待分析的文本消息
    sentimentThreshold: float = 0.5  # 情感识别阈值，默认为0.5

class IntentEmotionRequest(CommonRequest):
    """获取用户对话意图与情感 - 请求"""
    reqHeader: ReqHeader
    reqBody: IntentEmotionRequestBody


# 定义响应体的数据模型
class IntentEmotionResponseBody(BaseModel):
    success: bool  # 请求是否成功的标志
    chatId: str
    message: str
    sentiment: Optional[Dict] = None  # 情感分析的结果
    # 新增相似文本查找结果
    intent: str = 'Unknown'
    keyInfo: Optional[Dict] = {"idNumbers": [], "phoneNumbers": []}

class IntentEmotionResponse(CommonResponse):
    """获取用户对话意图与情感 - 响应"""
    respHeader: RespHeader
    respMsgAuth: Optional[Any] = None
    respBody: IntentEmotionResponseBody
    respAttach: Optional[Any] = None


class BaseProcessor:
    """基础处理器基类，提供通用功能"""
    
    @staticmethod
    def generate_global_serial_number():
        """生成全局序列号"""
        return f"{uuid.uuid4().hex[:15].upper()}N{datetime.now().strftime('%Y%m%d%H%M%S%f')[:17]}"
    
    @staticmethod
    def format_datetime_for_response():
        """格式化响应时间"""
        return datetime.now().strftime('%Y%m%d %H:%M:%S.%f')[:-3]

class RequestHandler:
    """请求处理器"""
    
    @staticmethod
    def parse_request(request_data: dict) -> tuple:
        """
        解析请求数据，提取header和body
        
        Args:
            request_data: 原始请求数据
            
        Returns:
            tuple: (req_header, req_body)
        """
        req_header_data = request_data.get('reqHeader', {})
        req_body = request_data.get('reqBody', {})
        
        # 创建请求头对象
        req_header = ReqHeader(**req_header_data)
        
        return req_header, req_body
    
    @staticmethod
    def validate_body(req_body: dict, body_model_class) -> BaseModel:
        """
        验证请求体数据
        
        Args:
            req_body: 请求体数据
            body_model_class: 对应的Pydantic模型类
            
        Returns:
            BaseModel: 验证后的请求体对象
        """
        return body_model_class(**req_body)


class ResponseHandler:
    """响应处理器"""
    
    @classmethod
    def create_success_response(
        cls,
        resp_body_data: Dict,
        exec_code: str = "e123450647H2N",
        resp_status: str = "00"
    ) -> IntentEmotionResponse:
        """
        创建成功响应
        
        Args:
            resp_body_data: 响应体数据
            exec_code: 执行代码
            resp_status: 响应状态
            
        Returns:
            CommonResponse: 成功响应对象
        """
        current_time = BaseProcessor.format_datetime_for_response()
        global_ser_no = BaseProcessor.generate_global_serial_number()
        
        response_header = RespHeader(
            formatVer="v1",
            globalSerNo=global_ser_no,
            txnSerNo="0000000000000000",
            parentTxnSerNo="0000000000000000",
            execCode=exec_code,
            respTime=current_time,
            respStatus=resp_status,
            msgStatus="2"
        )
        
        response_body = resp_body_data
        
        response = IntentEmotionResponse(
            respHeader=response_header,
            respBody=response_body
        )
        
        return response

    @classmethod
    def create_error_response(
        cls,
        error_msg: str,
        error_code: str = "02",
        exec_code: str = "e123450647H2N",
        additional_data: Optional[Dict] = None
    ) -> IntentEmotionResponse:
        """
        创建错误响应
        
        Args:
            error_msg: 错误消息
            error_code: 错误代码
            exec_code: 执行代码
            additional_data: 额外数据
            
        Returns:
            CommonResponse: 错误响应对象
        """
        current_time = BaseProcessor.format_datetime_for_response()
        global_ser_no = BaseProcessor.generate_global_serial_number()
        
        response_header = ResponseHeader(
            formatVer="v1",
            globalSerNo=global_ser_no,
            txnSerNo="0000000000000000",
            parentTxnSerNo="0000000000000000",
            execCode=exec_code,
            respTime=current_time,
            respStatus=error_code
        )
        
        # 准备响应体数据
        resp_body_data = {
            "errCode": error_code,
            "errMsg": error_msg,
            "respStatus": error_code
        }
        
        if additional_data:
            resp_body_data.update(additional_data)
        
        response_body = resp_body_data
        
        response = IntentEmotionResponse(
            respHeader=response_header,
            respBody=response_body
        )
        
        return response

