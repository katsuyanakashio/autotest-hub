# app/crud/test_crud.py
from sqlalchemy.orm import Session
from app.models import test_model
from app.schemas import test_schema
from typing import List

# TestSuite CRUD
def create_test_suite(db: Session, suite: test_schema.TestSuiteCreate):
    db_suite = test_model.TestSuite(**suite.model_dump())
    db.add(db_suite)
    db.commit()
    db.refresh(db_suite)
    return db_suite

def get_test_suites(db: Session, skip: int = 0, limit: int = 100):
    return db.query(test_model.TestSuite).offset(skip).limit(limit).all()

def get_test_suite(db: Session, suite_id: int):
    return db.query(test_model.TestSuite).filter(test_model.TestSuite.id == suite_id).first()

# TestCase CRUD
def create_test_case(db: Session, case: test_schema.TestCaseCreate):
    db_case = test_model.TestCase(**case.model_dump())
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    return db_case

def get_test_cases_by_suite(db: Session, suite_id: int):
    return db.query(test_model.TestCase).filter(test_model.TestCase.suite_id == suite_id).all()

# TestExecution CRUD
def create_test_execution(db: Session, execution: test_schema.TestExecutionCreate):
    db_execution = test_model.TestExecution(**execution.model_dump())
    db.add(db_execution)
    db.commit()
    db.refresh(db_execution)
    return db_execution

def get_test_executions(db: Session, suite_id: int = None, limit: int = 50):
    query = db.query(test_model.TestExecution)
    if suite_id:
        query = query.filter(test_model.TestExecution.suite_id == suite_id)
    return query.order_by(test_model.TestExecution.executed_at.desc()).limit(limit).all()

def get_execution_statistics(db: Session, suite_id: int = None):
    """統計情報を取得"""
    query = db.query(test_model.TestExecution)
    if suite_id:
        query = query.filter(test_model.TestExecution.suite_id == suite_id)
    
    executions = query.all()
    
    total = len(executions)
    passed = len([e for e in executions if e.status == 'passed'])
    failed = len([e for e in executions if e.status == 'failed'])
    errors = len([e for e in executions if e.status == 'error'])
    
    return {
        'total': total,
        'passed': passed,
        'failed': failed,
        'errors': errors,
        'success_rate': (passed / total * 100) if total > 0 else 0
    }