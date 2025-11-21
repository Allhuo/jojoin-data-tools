from fastapi import APIRouter, Depends, HTTPException, Query, Path, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, distinct
from typing import List, Dict, Any, Optional
from datetime import datetime
import random
import logging
from collections import defaultdict

from ..database.connection import get_jojoin_db, get_testmy_db
from ..models.models import MonthlyReferralStats, User
from ..models.schemas import LeaderboardResponse, UserBase
from ..config.settings import settings

router = APIRouter(
    prefix="/leaderboard",
    tags=["leaderboard"],
)

# 设置日志
logger = logging.getLogger("leaderboard-api")

# 辅助函数：获取当前月份，格式为yyyy-mm
def get_current_month() -> str:
    return datetime.now().strftime("%Y-%m")

# 辅助函数：确定趋势
def determine_trend() -> str:
    """随机生成趋势，实际应用中应该基于历史数据分析"""
    return random.choice(["up", "down"])

# 辅助函数：确定用户等级
def determine_level(invites: int) -> int:
    """根据推荐人数估算用户等级，实际应用中应该从数据库获取"""
    base_level = 10
    return base_level + min(20, invites // 2)

@router.get("", response_model=LeaderboardResponse)
async def get_leaderboard(
    request: Request,  # 添加request参数以获取请求详情
    month: Optional[str] = Query(None, description="查询月份，格式yyyy-mm，默认为当前月"),
    current_uid: Optional[str] = Query(None, description="当前用户ID，不提供则不返回当前用户信息"),
    jojoin_db: Session = Depends(get_jojoin_db),
    testmy_db: Session = Depends(get_testmy_db),
):
    """获取推荐排行榜数据"""
    # 详细记录请求信息
    logger.info(f"排行榜请求 - URL: {request.url}")
    logger.info(f"排行榜请求 - 方法: {request.method}")
    logger.info(f"排行榜请求 - 查询参数: {dict(request.query_params)}")
    logger.info(f"排行榜请求 - 头信息: {dict(request.headers)}")
    
    # 默认使用当前月份
    query_month = month or get_current_month()
    
    # 获取指定月份的推荐数据，按推荐注册数排序
    try:
        logger.info(f"查询月份 {query_month} 的排行榜数据")
        logger.info(f"当前用户ID: {current_uid}")
        
        # 使用聚合函数获取每个用户的最大推荐数，避免重复
        uid_stats = {}
        
        # 先获取所有满足条件的记录
        all_stats = jojoin_db.query(
            MonthlyReferralStats
        ).filter(
            MonthlyReferralStats.month == query_month
        ).all()
        
        logger.info(f"找到原始记录 {len(all_stats)} 条")
        
        # 对每个UID，选择推荐数最高的记录
        for stat in all_stats:
            if stat.uid not in uid_stats or stat.referral_count > uid_stats[stat.uid].referral_count:
                uid_stats[stat.uid] = stat
        
        # 转换为列表并排序
        referral_stats = list(uid_stats.values())
        referral_stats.sort(key=lambda x: (x.referral_count, x.uid), reverse=True)
        
        logger.info(f"去重后找到 {len(referral_stats)} 条推荐记录")
        
        # 调试输出前10条记录的排序情况
        for i, stat in enumerate(referral_stats[:10], 1):
            logger.info(f"排名 {i}: UID={stat.uid}, 推荐数={stat.referral_count}")
            
    except Exception as e:
        logger.error(f"查询推荐数据时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询数据库失败: {str(e)}")
    
    # 获取所有出现在推荐数据中的uid列表
    all_uids = [stat.uid for stat in referral_stats]
    
    # 查询这些uid对应的用户信息
    users_info = {}
    if all_uids:
        try:
            users_data = testmy_db.query(User).filter(User.uid.in_(all_uids)).all()
            users_info = {user.uid: user for user in users_data}
            logger.info(f"找到 {len(users_info)} 个用户信息")
        except Exception as e:
            logger.error(f"查询用户信息时出错: {str(e)}")
    
    # 默认头像路径
    default_avatar = "https://wechat.jojoin.us/leaderboard/images/default_avatar.jpeg"
    
    # 准备排行榜数据
    leaderboard_users = []
    uid_to_user = {}  # 用于跟踪UID和构建的用户对象的映射
    
    for rank, stat in enumerate(referral_stats, 1):
        user_info = users_info.get(stat.uid)
        
        # 为没有昵称和头像的用户设置默认值
        nickname = f"用户{stat.uid[-6:]}"
        avatar = default_avatar
        
        if user_info:
            # 如果存在用户信息，但昵称为空，使用默认昵称
            if user_info.wechat_nickname:
                nickname = user_info.wechat_nickname
                
            # 如果存在用户信息，但头像为空，使用默认头像
            if user_info.avatar_url:
                avatar = user_info.avatar_url
        
        user_data = UserBase(
            rank=rank,
            name=nickname,
            invites=stat.referral_count,
            avatar=avatar,
            trend=determine_trend(),
            level=determine_level(stat.referral_count)
        )
        
        leaderboard_users.append(user_data)
        uid_to_user[stat.uid] = user_data  # 记录UID到用户对象的映射
    
    # 获取前10名
    top_ten = leaderboard_users[:10] if leaderboard_users else []
    
    # 分割前三名和剩余列表
    top_three = top_ten[:3]
    rest_list = top_ten[3:10]
    
    # 查找当前用户信息
    current_user = None
    if current_uid:
        # 查找当前用户在排行榜中的位置
        current_user_rank = uid_to_user.get(current_uid)
        
        if not current_user_rank:
            # 如果用户不在排行榜中，获取其基本信息，但显示为0推荐
            current_user_info = testmy_db.query(User).filter(User.uid == current_uid).first()
            
            nickname = f"用户{current_uid[-6:]}"
            avatar = default_avatar
            
            if current_user_info:
                if current_user_info.wechat_nickname:
                    nickname = current_user_info.wechat_nickname
                if current_user_info.avatar_url:
                    avatar = current_user_info.avatar_url
            
            # 不再查询推荐数据，直接设置为0，表示暂无推荐
            current_user_rank = UserBase(
                rank=0,  # 排名0表示未上榜
                name=nickname,
                invites=0,  # 推荐数为0
                avatar=avatar,
                trend="up",
                level=determine_level(0)
            )
        
        current_user = current_user_rank
    else:
        # 如果未提供current_uid，创建一个默认的当前用户
        current_user = UserBase(
            rank=0,
            name="未登录用户",
            invites=0,
            avatar=default_avatar,
            trend="up",
            level=10
        )
    
    # 构建响应
    response = LeaderboardResponse(
        top_three=top_three,
        rest_list=rest_list,
        current_user=current_user
    )
    
    logger.info(f"排行榜数据准备完成: 前三名={len(top_three)}人, 剩余列表={len(rest_list)}人")
    logger.info(f"返回响应: {response}")
    
    return response 