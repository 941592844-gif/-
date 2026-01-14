"""
配置文件
"""
import os
from datetime import datetime


# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据文件路径
EXCEL_FILE_PATH = os.path.join(BASE_DIR, "data", "welx元素库.xlsx")

# 日志配置
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, f"auto_test_{datetime.now().strftime('%Y%m%d')}.log")

# 报告配置
REPORT_DIR = os.path.join(BASE_DIR, "reports")
ALLURE_RESULTS_DIR = os.path.join(REPORT_DIR, "allure-results")
ALLURE_REPORT_DIR = os.path.join(REPORT_DIR, "allure-report")

# 截图目录
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

# Appium配置
DEFAULT_CAPABILITIES = {
    "platformName": "iOS",
    "platformVersion": "18.7.3",  # 修改为你的iOS版本
    "deviceName": "iPhone",      # 修改为你的设备名称
    "automationName": "XCUITest",
    "bundleId": "com.welxapp.teamiu",  # 修改为你的应用Bundle ID
    "udid": "00008020-000B18A40A60802E",  # 设备UDID，可以为空
    "noReset": True,
    "newCommandTimeout": 300,
    "wdaLaunchTimeout": 120000,
    "wdaConnectionTimeout": 240000,
}

# Appium服务器地址
DEFAULT_APPIUM_SERVER = "http://192.168.30.173:4723"  # 修改为你的macOS虚拟机IP

# 等待时间配置
IMPLICIT_WAIT = 10
EXPLICIT_WAIT = 20
POLL_FREQUENCY = 0.5

# 测试配置
MAX_RETRIES = 3
RETRY_DELAY = 2