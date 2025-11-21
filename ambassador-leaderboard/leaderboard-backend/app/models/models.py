from sqlalchemy import Column, Integer, String, Text
from ..database.connection import JojoinBase, TestMyBase

class MonthlyReferralStats(JojoinBase):
    """月度推荐统计表"""
    __tablename__ = "monthly_referral_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    uid = Column(String(255), index=True)  # 用户ID
    month = Column(String(7))  # 月份，格式：yyyy-mm
    referral_count = Column(Integer, default=0)  # 推荐注册数
    trial_count = Column(Integer, default=0)  # 推荐试听数
    paid_count = Column(Integer, default=0)  # 推荐付费数

class User(TestMyBase):
    """用户表"""
    __tablename__ = "user"
    
    id = Column(Integer, primary_key=True, index=True)
    uid = Column(String(255), index=True, unique=True)  # 用户ID
    wechat_nickname = Column(String(255))  # 微信昵称
    avatar_url = Column(Text)  # 头像链接 