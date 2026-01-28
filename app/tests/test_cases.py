# app/tests/test_cases.py
from app.tests.selenium_runner import SeleniumTestRunner
from sqlalchemy.orm import Session
from app.crud import test_crud
from app.schemas import test_schema

class TestExecutor:
    def __init__(self, db: Session):
        self.db = db
        self.runner = SeleniumTestRunner()
    
    def execute_test_suite(self, suite_id: int):
        """テストスイート全体を実行"""
        suite = test_crud.get_test_suite(self.db, suite_id)
        if not suite:
            return {"error": "Test suite not found"}
        
        test_cases = test_crud.get_test_cases_by_suite(self.db, suite_id)
        
        self.runner.setup_driver()
        results = []
        
        try:
            for case in test_cases:
                result = self.execute_single_test(suite, case)
                results.append(result)
                
                # 結果を保存
                execution_data = test_schema.TestExecutionCreate(
                    suite_id=suite_id,
                    case_id=case.id,
                    status=result['status'],
                    execution_time=result['execution_time'],
                    error_message=result.get('error_message'),
                    screenshot_path=result.get('screenshot_path')
                )
                test_crud.create_test_execution(self.db, execution_data)
        
        finally:
            self.runner.teardown_driver()
        
        return {
            'suite_name': suite.name,
            'total_tests': len(results),
            'passed': len([r for r in results if r['status'] == 'passed']),
            'failed': len([r for r in results if r['status'] == 'failed']),
            'errors': len([r for r in results if r['status'] == 'error']),
            'results': results
        }
    
    def execute_single_test(self, suite, case):
        """単一のテストケースを実行"""
        if case.test_type == 'page_load':
            return self.runner.test_page_load(suite.target_url, case.expected_result)
        
        elif case.test_type == 'element_exists':
            return self.runner.test_element_exists(suite.target_url, case.selector)
        
        elif case.test_type == 'link_navigation':
            return self.runner.test_link_navigation(suite.target_url, case.selector, case.expected_result)
        
        else:
            return {
                'status': 'error',
                'execution_time': 0,
                'error_message': f"Unknown test type: {case.test_type}"
            }