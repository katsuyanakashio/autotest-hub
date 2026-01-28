# app/models/test_model.py
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean
from sqlalchemy.sql import func
from app.core.database import Base

class TestSuite(Base):
    """テストスイート(テストのグループ)"""
    __tablename__ = "test_suites"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    target_url = Column(String(500), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class TestCase(Base):
    """個別のテストケース"""
    __tablename__ = "test_cases"
    
    id = Column(Integer, primary_key=True, index=True)
    suite_id = Column(Integer)  # 外部キーは後で追加
    name = Column(String(200), nullable=False)
    description = Column(Text)
    test_type = Column(String(50))  # 'login', 'search', 'form' など
    selector = Column(String(500))  # CSSセレクタ
    expected_result = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TestExecution(Base):
    """テスト実行結果"""
    __tablename__ = "test_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    suite_id = Column(Integer)
    case_id = Column(Integer)
    status = Column(String(20))  # 'passed', 'failed', 'error'
    execution_time = Column(Float)  # 秒
    error_message = Column(Text, nullable=True)
    screenshot_path = Column(String(500), nullable=True)
    executed_at = Column(DateTime(timezone=True), server_default=func.now())