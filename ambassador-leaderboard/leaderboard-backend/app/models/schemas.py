from pydantic import BaseModel
from typing import Optional, List, Literal, Dict, Any

class UserBase(BaseModel):
    """用户基础信息"""
    rank: int
    name: str
    invites: int
    avatar: str
    trend: Optional[Literal["up", "down"]] = None
    level: Optional[int] = None

class LeaderboardResponse(BaseModel):
    """排行榜响应"""
    top_three: List[UserBase]
    rest_list: List[UserBase]
    current_user: UserBase

class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str
    environment: str
    version: str

class WechatAuthURLResponse(BaseModel):
    """微信授权URL响应"""
    auth_url: str
    debug_info: Optional[Dict[str, Any]] = None

class WechatUserInfo(BaseModel):
    """微信用户信息"""
    uid: Optional[str] = None
    openid: str
    nickname: Optional[str] = None
    headimgurl: Optional[str] = None
    
class WechatAuthResponse(BaseModel):
    """微信授权响应"""
    success: bool
    user_info: Optional[WechatUserInfo] = None
    error: Optional[str] = None
    message: Optional[str] = None 