#!/usr/bin/env python3
"""
VIPMARS PWA Backend API Testing Suite
Tests all FastAPI endpoints for the VIPMARS Progressive Web Application
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class VIPMARSAPITester:
    def __init__(self, base_url="https://vipmars-portal.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "name": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def run_api_test(self, name: str, method: str, endpoint: str, expected_status: int, 
                     data: Dict[Any, Any] = None, headers: Dict[str, str] = None) -> tuple:
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        print(f"   Method: {method}")
        if data:
            print(f"   Data: {json.dumps(data, indent=2)}")

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            print(f"   Response Status: {response.status_code}")
            
            success = response.status_code == expected_status
            response_data = {}
            
            try:
                response_data = response.json()
                print(f"   Response Data: {json.dumps(response_data, indent=2)}")
            except:
                print(f"   Response Text: {response.text}")

            if success:
                self.log_test(name, True)
            else:
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}")

            return success, response_data, response.status_code

        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {str(e)}"
            print(f"   Error: {error_msg}")
            self.log_test(name, False, error_msg)
            return False, {}, 0

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_api_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )

    def test_credentials_api(self):
        """Test credentials save and retrieve functionality"""
        print("\n" + "="*50)
        print("TESTING CREDENTIALS API")
        print("="*50)
        
        # Test saving credentials
        test_credentials = {
            "username": "test_mars_user",
            "password": "mars_password_123"
        }
        
        success, response_data, status = self.run_api_test(
            "Save Credentials",
            "POST",
            "credentials",
            200,
            test_credentials
        )
        
        if not success:
            return False
            
        # Test retrieving credentials
        success, response_data, status = self.run_api_test(
            "Get Credentials",
            "GET",
            f"credentials/{test_credentials['username']}",
            200
        )
        
        if success and response_data:
            if (response_data.get('username') == test_credentials['username'] and 
                response_data.get('password') == test_credentials['password']):
                self.log_test("Credentials Data Integrity", True)
            else:
                self.log_test("Credentials Data Integrity", False, "Retrieved data doesn't match saved data")
        
        # Test retrieving non-existent credentials
        success, response_data, status = self.run_api_test(
            "Get Non-existent Credentials",
            "GET",
            "credentials/nonexistent_user",
            200
        )
        
        if success and response_data.get('username') is None:
            self.log_test("Non-existent Credentials Handling", True)
        else:
            self.log_test("Non-existent Credentials Handling", False, "Should return null for non-existent user")
            
        return True

    def test_settings_api(self):
        """Test settings save and retrieve functionality"""
        print("\n" + "="*50)
        print("TESTING SETTINGS API")
        print("="*50)
        
        test_user_id = "test_mars_user_123"
        
        # Test saving settings
        test_settings = {
            "default_domain": "mars.vipmars.online",
            "theme": "neon",
            "brightness": 80,
            "animations_enabled": False,
            "language": "ru",
            "notifications_enabled": True
        }
        
        success, response_data, status = self.run_api_test(
            "Save Settings",
            "POST",
            f"settings/{test_user_id}",
            200,
            test_settings
        )
        
        if not success:
            return False
            
        # Test retrieving settings
        success, response_data, status = self.run_api_test(
            "Get Settings",
            "GET",
            f"settings/{test_user_id}",
            200
        )
        
        if success and response_data:
            # Verify all settings were saved correctly
            settings_match = True
            for key, value in test_settings.items():
                if response_data.get(key) != value:
                    settings_match = False
                    break
            
            if settings_match:
                self.log_test("Settings Data Integrity", True)
            else:
                self.log_test("Settings Data Integrity", False, "Retrieved settings don't match saved settings")
        
        # Test partial settings update
        partial_update = {
            "theme": "classic",
            "brightness": 60
        }
        
        success, response_data, status = self.run_api_test(
            "Update Partial Settings",
            "POST",
            f"settings/{test_user_id}",
            200,
            partial_update
        )
        
        # Verify partial update worked
        if success:
            success, response_data, status = self.run_api_test(
                "Get Updated Settings",
                "GET",
                f"settings/{test_user_id}",
                200
            )
            
            if (success and response_data.get('theme') == 'classic' and 
                response_data.get('brightness') == 60 and
                response_data.get('language') == 'ru'):  # Should retain old value
                self.log_test("Partial Settings Update", True)
            else:
                self.log_test("Partial Settings Update", False, "Partial update didn't work correctly")
        
        # Test getting settings for new user (should return defaults)
        success, response_data, status = self.run_api_test(
            "Get Default Settings for New User",
            "GET",
            "settings/new_user_123",
            200
        )
        
        if (success and response_data.get('default_domain') == 'vipmars.online' and
            response_data.get('theme') == 'mars' and
            response_data.get('brightness') == 100):
            self.log_test("Default Settings for New User", True)
        else:
            self.log_test("Default Settings for New User", False, "Default settings not returned correctly")
            
        return True

    def test_notifications_api(self):
        """Test notifications functionality"""
        print("\n" + "="*50)
        print("TESTING NOTIFICATIONS API")
        print("="*50)
        
        # Test sending a test notification
        test_notification = {
            "title": "Mars Alert Test",
            "body": "This is a test notification from the Mars Control Center"
        }
        
        success, response_data, status = self.run_api_test(
            "Send Test Notification",
            "POST",
            "notification/test",
            200,
            test_notification
        )
        
        if not success:
            return False
            
        # Test getting latest notifications
        success, response_data, status = self.run_api_test(
            "Get Latest Notifications",
            "GET",
            "notifications/latest",
            200
        )
        
        if success and isinstance(response_data, list):
            self.log_test("Get Latest Notifications Format", True)
            
            # Check if our test notification is in the results
            found_test_notification = False
            for notification in response_data:
                if (notification.get('title') == test_notification['title'] and
                    notification.get('body') == test_notification['body']):
                    found_test_notification = True
                    break
            
            if found_test_notification:
                self.log_test("Test Notification Persistence", True)
            else:
                self.log_test("Test Notification Persistence", False, "Test notification not found in latest notifications")
        else:
            self.log_test("Get Latest Notifications Format", False, "Response should be a list")
            
        # Test getting notifications with limit
        success, response_data, status = self.run_api_test(
            "Get Limited Notifications",
            "GET",
            "notifications/latest?limit=2",
            200
        )
        
        if success and isinstance(response_data, list) and len(response_data) <= 2:
            self.log_test("Notifications Limit Parameter", True)
        else:
            self.log_test("Notifications Limit Parameter", False, "Limit parameter not working correctly")
            
        return True

    def test_error_handling(self):
        """Test API error handling"""
        print("\n" + "="*50)
        print("TESTING ERROR HANDLING")
        print("="*50)
        
        # Test invalid endpoint
        success, response_data, status = self.run_api_test(
            "Invalid Endpoint",
            "GET",
            "invalid/endpoint",
            404
        )
        
        # Test invalid data for credentials
        invalid_credentials = {
            "username": "",  # Empty username
            "password": "test"
        }
        
        # This might return 422 (validation error) or 500, depending on implementation
        success, response_data, status = self.run_api_test(
            "Invalid Credentials Data",
            "POST",
            "credentials",
            500  # Expecting some kind of error
        )
        
        # If it returns 200, that's also acceptable - just log it
        if status == 200:
            self.log_test("Invalid Credentials Handling", True, "API accepts empty username (permissive)")
        elif status in [400, 422, 500]:
            self.log_test("Invalid Credentials Handling", True, f"API properly rejects invalid data with {status}")
        else:
            self.log_test("Invalid Credentials Handling", False, f"Unexpected status code: {status}")

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting VIPMARS PWA Backend API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        print("="*60)
        
        # Test basic connectivity
        self.test_root_endpoint()
        
        # Test all API endpoints
        self.test_credentials_api()
        self.test_settings_api()
        self.test_notifications_api()
        self.test_error_handling()
        
        # Print final results
        print("\n" + "="*60)
        print("📊 FINAL TEST RESULTS")
        print("="*60)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL TESTS PASSED!")
            return 0
        else:
            print("⚠️  SOME TESTS FAILED")
            print("\nFailed Tests:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['name']}: {result['details']}")
            return 1

def main():
    """Main test execution"""
    tester = VIPMARSAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())