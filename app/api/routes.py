# app/api/routes.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas import test_schema
from app.crud import test_crud
from app.tests.test_cases import TestExecutor

router = APIRouter()

# TestSuite エンドポイント
@router.post("/test-suites/", response_model=test_schema.TestSuite)
def create_test_suite(suite: test_schema.TestSuiteCreate, db: Session = Depends(get_db)):
    """テストスイートを作成"""
    return test_crud.create_test_suite(db, suite)

@router.get("/test-suites/", response_model=List[test_schema.TestSuite])
def read_test_suites(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """テストスイート一覧を取得"""
    return test_crud.get_test_suites(db, skip=skip, limit=limit)

@router.get("/test-suites/{suite_id}", response_model=test_schema.TestSuite)
def read_test_suite(suite_id: int, db: Session = Depends(get_db)):
    """特定のテストスイートを取得"""
    suite = test_crud.get_test_suite(db, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Test suite not found")
    return suite

# TestCase エンドポイント
@router.post("/test-cases/", response_model=test_schema.TestCase)
def create_test_case(case: test_schema.TestCaseCreate, db: Session = Depends(get_db)):
    """テストケースを作成"""
    return test_crud.create_test_case(db, case)

@router.get("/test-suites/{suite_id}/cases", response_model=List[test_schema.TestCase])
def read_test_cases(suite_id: int, db: Session = Depends(get_db)):
    """特定のテストスイートのテストケース一覧"""
    return test_crud.get_test_cases_by_suite(db, suite_id)

# TestExecution エンドポイント
@router.get("/test-executions/", response_model=List[test_schema.TestExecution])
def read_test_executions(suite_id: int = None, limit: int = 50, db: Session = Depends(get_db)):
    """テスト実行結果一覧"""
    return test_crud.get_test_executions(db, suite_id=suite_id, limit=limit)

@router.get("/test-executions/statistics")
def read_execution_statistics(suite_id: int = None, db: Session = Depends(get_db)):
    """統計情報を取得"""
    return test_crud.get_execution_statistics(db, suite_id=suite_id)

# テスト実行エンドポイント
@router.post("/test-suites/{suite_id}/execute")
async def execute_test_suite(suite_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """テストスイートを実行"""
    suite = test_crud.get_test_suite(db, suite_id)
    if not suite:
        raise HTTPException(status_code=404, detail="Test suite not found")
    
    # バックグラウンドでテスト実行
    def run_tests():
        executor = TestExecutor(db)
        return executor.execute_test_suite(suite_id)
    
    background_tasks.add_task(run_tests)
    
    return {
        "message": f"Test suite '{suite.name}' execution started",
        "suite_id": suite_id
    }