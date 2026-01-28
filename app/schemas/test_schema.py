# app/schemas/test_schema.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# TestSuite スキーマ
class TestSuiteBase(BaseModel):
    name: str
    description: Optional[str] = None
    target_url: str

class TestSuiteCreate(TestSuiteBase):
    pass

class TestSuite(TestSuiteBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# TestCase スキーマ
class TestCaseBase(BaseModel):
    suite_id: int
    name: str
    description: Optional[str] = None
    test_type: str
    selector: str
    expected_result: str

class TestCaseCreate(TestCaseBase):
    pass

class TestCase(TestCaseBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# TestExecution スキーマ
class TestExecutionBase(BaseModel):
    suite_id: int
    case_id: int
    status: str
    execution_time: float
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None

class TestExecutionCreate(TestExecutionBase):
    pass

class TestExecution(TestExecutionBase):
    id: int
    executed_at: datetime
    
    class Config:
        from_attributes = True