# app/tests/selenium_runner.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime
import time
import os

class SeleniumTestRunner:
    def __init__(self):
        self.driver = None
        self.screenshot_dir = "app/static/screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
    
    def setup_driver(self):
        """Chromeドライバーをセットアップ"""
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')  # ヘッドレスモード
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--window-size=1920,1080')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        return self.driver
    
    def teardown_driver(self):
        """ドライバーを終了"""
        if self.driver:
            self.driver.quit()
    
    def take_screenshot(self, test_name: str) -> str:
        """スクリーンショットを保存"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{test_name}_{timestamp}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        self.driver.save_screenshot(filepath)
        return filepath
    
    def test_page_load(self, url: str, expected_title: str = None):
        """ページ読み込みテスト"""
        start_time = time.time()
        result = {
            'status': 'passed',
            'execution_time': 0,
            'error_message': None,
            'screenshot_path': None
        }
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            if expected_title and expected_title not in self.driver.title:
                result['status'] = 'failed'
                result['error_message'] = f"Expected title: {expected_title}, Got: {self.driver.title}"
                result['screenshot_path'] = self.take_screenshot("page_load_failed")
            else:
                result['screenshot_path'] = self.take_screenshot("page_load_success")
                
        except Exception as e:
            result['status'] = 'error'
            result['error_message'] = str(e)
            result['screenshot_path'] = self.take_screenshot("page_load_error")
        
        finally:
            result['execution_time'] = time.time() - start_time
        
        return result
    
    def test_element_exists(self, url: str, selector: str, selector_type: str = 'css'):
        """要素存在チェック"""
        start_time = time.time()
        result = {
            'status': 'passed',
            'execution_time': 0,
            'error_message': None,
            'screenshot_path': None
        }
        
        try:
            self.driver.get(url)
            
            by_type = By.CSS_SELECTOR if selector_type == 'css' else By.XPATH
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((by_type, selector))
            )
            
            result['screenshot_path'] = self.take_screenshot("element_found")
            
        except Exception as e:
            result['status'] = 'failed'
            result['error_message'] = f"Element not found: {selector}"
            result['screenshot_path'] = self.take_screenshot("element_not_found")
        
        finally:
            result['execution_time'] = time.time() - start_time
        
        return result
    
    def test_form_submission(self, url: str, form_data: dict):
        """フォーム送信テスト"""
        start_time = time.time()
        result = {
            'status': 'passed',
            'execution_time': 0,
            'error_message': None,
            'screenshot_path': None
        }
        
        try:
            self.driver.get(url)
            
            # フォーム入力
            for selector, value in form_data.items():
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                element.clear()
                element.send_keys(value)
            
            # 送信ボタンクリック
            submit_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            submit_button.click()
            
            time.sleep(2)  # 結果待ち
            result['screenshot_path'] = self.take_screenshot("form_submitted")
            
        except Exception as e:
            result['status'] = 'error'
            result['error_message'] = str(e)
            result['screenshot_path'] = self.take_screenshot("form_error")
        
        finally:
            result['execution_time'] = time.time() - start_time
        
        return result
    
    def test_link_navigation(self, url: str, link_text: str, expected_url: str = None):
        """リンククリックテスト"""
        start_time = time.time()
        result = {
            'status': 'passed',
            'execution_time': 0,
            'error_message': None,
            'screenshot_path': None
        }
        
        try:
            self.driver.get(url)
            
            link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.LINK_TEXT, link_text))
            )
            link.click()
            
            time.sleep(2)
            
            if expected_url and expected_url not in self.driver.current_url:
                result['status'] = 'failed'
                result['error_message'] = f"Expected URL: {expected_url}, Got: {self.driver.current_url}"
            
            result['screenshot_path'] = self.take_screenshot("link_navigation")
            
        except Exception as e:
            result['status'] = 'error'
            result['error_message'] = str(e)
            result['screenshot_path'] = self.take_screenshot("link_error")
        
        finally:
            result['execution_time'] = time.time() - start_time
        
        return result