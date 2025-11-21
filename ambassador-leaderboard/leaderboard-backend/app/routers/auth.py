from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse, JSONResponse
import httpx
import hashlib
import logging
from urllib.parse import urlencode
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from ..config.settings import settings
from ..models.schemas import WechatAuthURLResponse

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

# 设置日志
logger = logging.getLogger("leaderboard-api")

# 计算签名
def calculate_signature(app_id: str, final_redirect: str, app_key: str) -> str:
    """计算签名"""
    raw_str = f"{app_id}:{final_redirect}:{app_key}"
    return hashlib.sha256(raw_str.encode()).hexdigest()

@router.get("/wechat-login", response_model=WechatAuthURLResponse)
async def wechat_login(
    final_redirect: str = Query(..., description="授权成功后的最终重定向URL"),
    state: Optional[str] = Query(None, description="状态参数，会在回调时原样返回"),
    uid: Optional[str] = Query(None, description="用户ID，如果有"),
):
    """生成微信登录链接"""
    try:
        # 如果提供了uid，将其添加到state中
        if uid and not state:
            # 添加随机字符串增加安全性
            import random
            random_str = ''.join(random.choice('0123456789abcdef') for _ in range(8))
            state = f"uid_{uid}_{random_str}"
            
        # 计算签名
        signature = calculate_signature(
            settings.WECHAT_AUTH_APP_ID,
            final_redirect,
            settings.WECHAT_AUTH_SECRET
        )
        
        # 构建授权请求参数
        auth_params = {
            "redirect_uri": settings.WECHAT_AUTH_REDIRECT_URI,
            "app_id": settings.WECHAT_AUTH_APP_ID,
            "signature": signature,
            "final_redirect": final_redirect
        }
        
        # 如果提供了state参数，添加到请求中
        if state:
            auth_params["state"] = state
            
        # 构建授权URL
        auth_url = f"{settings.WECHAT_AUTH_API_BASE}/wechat/auth?{urlencode(auth_params)}"
        
        # 请求微信授权URL
        async with httpx.AsyncClient() as client:
            response = await client.get(auth_url)
            
            if response.status_code != 200:
                logger.error(f"微信授权请求失败: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail="微信授权请求失败")
            
            # 解析授权URL
            data = response.json()
            wechat_auth_url = data.get("auth_url")
            
            if not wechat_auth_url:
                logger.error(f"获取微信授权URL失败: {data}")
                raise HTTPException(status_code=500, detail="获取微信授权URL失败")
            
            # 检查授权URL是否包含错误格式的redirect参数
            if "redirect_https" in wechat_auth_url:
                logger.warning(f"检测到错误的redirect参数格式: redirect_https")
                # 尝试修复URL - 将redirect_https替换为正确的参数
                wechat_auth_url = wechat_auth_url.replace("redirect_https", "final_redirect")
                logger.info(f"修复后的授权URL: {wechat_auth_url}")
            
            return {"auth_url": wechat_auth_url}
    
    except Exception as e:
        logger.error(f"微信登录生成链接失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"微信登录生成链接失败: {str(e)}")

# 增加一个新的路由，与前端URL构建匹配
@router.get("/wechat/auth", response_model=WechatAuthURLResponse)
async def wechat_auth_for_frontend(
    redirect_uri: str = Query(..., description="微信授权回调URL"),
    state: Optional[str] = Query(None, description="状态参数，会在回调时原样返回"),
    final_redirect: Optional[str] = Query(None, description="授权成功后的最终重定向URL"),
    app_id: Optional[str] = Query(None, description="应用ID"),
    signature: Optional[str] = Query(None, description="签名"),
):
    """与前端URL构建匹配的微信授权路由"""
    
    logger.info(f"收到微信授权请求: redirect_uri={redirect_uri}, state={state}, final_redirect={final_redirect}, app_id={app_id}")
    
    # 如果应用ID不匹配，使用配置中的默认值
    if app_id != settings.WECHAT_AUTH_APP_ID:
        logger.warning(f"请求的应用ID {app_id} 与配置不匹配，使用默认值")
        app_id = settings.WECHAT_AUTH_APP_ID
    
    if not final_redirect:
        logger.error("未提供final_redirect参数")
        raise HTTPException(status_code=400, detail="必须提供final_redirect参数")
    
    # 确保final_redirect是正确的URL (应该包含leaderboard而不是lucky-wheel)
    if "leaderboard" not in final_redirect:
        logger.warning(f"final_redirect URL不包含'leaderboard': {final_redirect}")
    
    # 计算签名
    calc_signature = calculate_signature(
        settings.WECHAT_AUTH_APP_ID,
        final_redirect,
        settings.WECHAT_AUTH_SECRET
    )
    
    # 确保state不包含特殊符号&，以防止在构建URL时分割参数
    # 检查state是否包含&符号
    if state and "&" in state:
        logger.warning(f"state参数包含&符号，可能导致URL参数错误: {state}")
        # 编码state中的&符号
        state = state.replace("&", "%26")
        logger.info(f"编码后的state参数: {state}")
    
    # 构建授权请求参数
    auth_params = {
        "redirect_uri": settings.WECHAT_AUTH_REDIRECT_URI,
        "app_id": settings.WECHAT_AUTH_APP_ID,
        "signature": calc_signature,
        "final_redirect": final_redirect
    }
    
    # 如果提供了state参数，添加到请求中
    if state:
        auth_params["state"] = state
        
    # 构建授权URL
    auth_url = f"{settings.WECHAT_AUTH_API_BASE}/wechat/auth?{urlencode(auth_params)}"
    logger.info(f"构建的授权URL: {auth_url}")
    
    try:
        # 请求微信授权URL
        async with httpx.AsyncClient() as client:
            response = await client.get(auth_url)
            
            if response.status_code != 200:
                logger.error(f"微信授权请求失败: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail="微信授权请求失败")
            
            # 解析授权URL
            data = response.json()
            wechat_auth_url = data.get("auth_url")
            
            if not wechat_auth_url:
                logger.error(f"获取微信授权URL失败: {data}")
                raise HTTPException(status_code=500, detail="获取微信授权URL失败")
            
            # 检查并修复授权URL中的错误参数
            if "redirect_" in wechat_auth_url and "final_redirect" not in wechat_auth_url:
                logger.warning(f"检测到可能包含错误的redirect参数格式: {wechat_auth_url}")
                
                try:
                    # 使用正则表达式来检测和修复URL
                    import re
                    # 查找redirect_https或类似格式的参数
                    redirect_pattern = r'(redirect_https?)(%3A|:)([^&]+)'
                    match = re.search(redirect_pattern, wechat_auth_url)
                    
                    if match:
                        incorrect_param = match.group(0)
                        protocol = match.group(1).replace('redirect_', '')
                        separator = match.group(2)
                        path = match.group(3)
                        
                        logger.warning(f"发现错误参数: {incorrect_param}")
                        
                        # 构建正确的参数
                        correct_param = f"final_redirect={protocol}{separator}{path}"
                        logger.info(f"修正为: {correct_param}")
                        
                        # 替换URL中的参数
                        wechat_auth_url = wechat_auth_url.replace(incorrect_param, correct_param)
                        logger.info(f"修复后的微信授权URL: {wechat_auth_url}")
                except Exception as fix_err:
                    logger.error(f"修复URL时出错: {str(fix_err)}")
            
            # 分析返回的微信授权URL
            debug_info = {}
            try:
                # 解析URL以检查可能的问题
                from urllib.parse import urlparse, parse_qs
                parsed_url = urlparse(wechat_auth_url)
                qs = parse_qs(parsed_url.query)
                
                debug_info["parsed_url"] = {
                    "scheme": parsed_url.scheme,
                    "netloc": parsed_url.netloc,
                    "path": parsed_url.path,
                    "query": parsed_url.query,
                    "fragment": parsed_url.fragment
                }
                debug_info["query_params"] = qs
                
                # 检查state参数
                if 'state' in qs:
                    state_value = qs['state'][0]
                    logger.info(f"微信授权URL中的state参数: {state_value}")
                    debug_info["state"] = state_value
                    
                    # 检查是否存在可能导致问题的参数
                    problematic_params = []
                    for key in qs.keys():
                        if key.startswith('redirect_'):
                            problematic_param = f"{key}={qs[key][0]}"
                            logger.warning(f"发现可能导致问题的参数: {problematic_param}")
                            problematic_params.append(problematic_param)
                    
                    if problematic_params:
                        debug_info["problematic_params"] = problematic_params
            except Exception as parse_err:
                logger.error(f"分析授权URL时出错: {str(parse_err)}")
                debug_info["parse_error"] = str(parse_err)
            
            logger.info(f"返回微信授权URL: {wechat_auth_url}")
            return {"auth_url": wechat_auth_url, "debug_info": debug_info}
    
    except Exception as e:
        logger.error(f"微信登录生成链接失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"微信登录生成链接失败: {str(e)}")

@router.get("/wechat-callback")
async def wechat_callback():
    """处理微信认证回调 - 由于我们使用的是共享授权系统，此端点主要用于文档目的"""
    return {
        "message": "此端点不应被直接调用。微信回调应该由共享的微信授权系统处理。"
    } 