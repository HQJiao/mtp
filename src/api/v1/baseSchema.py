from pydantic import BaseModel
from typing import Dict, List, Optional


class ReqHeader(BaseModel):
    """请求头模型"""
    formatVer: Optional[str] = "v1"
    globalSerNo: Optional[str] = "0000000000000000"
    txnSerNo: Optional[str] = "0000000000000000"
    parentTxnSerNo: Optional[str] = "0000000000000000"
    execCode: Optional[str] = None
    reqTime: Optional[str] = None
    zipMethod: Optional[str] = "00"
    encryptFlag: Optional[str] = "0"
    encryptKeyVer: Optional[str] = None
    initialVector: Optional[str] = None
    serNo: Optional[str] = ""
    parentSerNo: Optional[str] = ""

class RespHeader(BaseModel):
    """响应头模型"""
    formatVer: str = "v1"
    globalSerNo: str
    txnSerNo: str = "0000000000000000"
    parentTxnSerNo: str = "0000000000000000"
    execCode: str
    respTime: str
    respStatus: str = "00"
    msgStatus: str = "2"
    zipMethod: str = "00"
    encryptFlag: str = "0"
    encryptKeyVer: Optional[str] = None
    initialVector: Optional[str] = None
    serNo: str = ""
    parentSerNo: str = ""


class CommonRequest(BaseModel):
    """通用请求模型"""
    reqHeader: ReqHeader = ReqHeader()
    reqBody: Dict

class CommonResponse(BaseModel):
    """通用响应模型"""
    respHeader: RespHeader
    respMsgAuth: Optional[Dict] = None
    respBody: Dict
    respAttach: Optional[Dict] = None

