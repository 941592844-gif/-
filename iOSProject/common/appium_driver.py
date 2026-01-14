"""
Appium驱动管理器
用于连接macOS虚拟机中的Appium Server
"""
from appium import webdriver
from appium.options.ios import XCUITestOptions
import threading
import time
import os
from loguru import logger


class AppiumDriver:
    """Appium驱动单例类"""
    _instance = None
    _lock = threading.Lock()
    driver = None

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
        return cls._instance

    def init_driver(self, capabilities=None):
        """
        初始化Appium驱动

        Args:
            capabilities: 自定义的capabilities，如果为None则使用默认配置
        """
        if self.driver is not None:
            logger.info("驱动已存在，使用现有驱动")
            return self.driver

        try:
            # 默认的capabilities配置
            if capabilities is None:
                capabilities = {
                    "platformName": "iOS",
                    "platformVersion": "18.7.3",  # 修改为你的iOS版本
                    "deviceName": "iPhone",  # 修改为你的设备名称
                    "automationName": "XCUITest",
                    "bundleId": "com.welxapp.teamiu",  # 修改为你的应用Bundle ID
                    "udid": os.getenv("IOS_UDID", "00008020-000B18A40A60802E"),  # 从环境变量获取UDID
                    "noReset": True,
                    "newCommandTimeout": 300,
                    "wdaLaunchTimeout": 120000,
                    "wdaConnectionTimeout": 240000,
                    "usePrebuiltWDA": True,
                    "useNewWDA": False,
                    "shouldUseSingletonTestManager": False
                }

            # 从环境变量获取Appium服务器地址
            appium_server = os.getenv(
                "APPIUM_SERVER",
                "http://192.168.30.173:4723"  # 修改为你的macOS虚拟机IP
            )

            logger.info(f"正在连接Appium Server: {appium_server}")
            logger.info(f"Capabilities: {capabilities}")

            # 创建驱动
            self.driver = webdriver.Remote(
                command_executor=appium_server,
                options=XCUITestOptions().load_capabilities(capabilities)
            )

            # 设置隐式等待
            self.driver.implicitly_wait(10)

            logger.info("Appium驱动初始化成功")
            return self.driver

        except Exception as e:
            logger.error(f"Appium驱动初始化失败: {e}")
            raise

    def get_driver(self):
        """获取驱动实例"""
        if self.driver is None:
            logger.warning("驱动未初始化，正在初始化...")
            return self.init_driver()
        return self.driver

    def quit_driver(self):
        """退出驱动"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Appium驱动已退出")
            except Exception as e:
                logger.error(f"退出驱动时出错: {e}")
            finally:
                self.driver = None

    def restart_driver(self):
        """重启驱动"""
        self.quit_driver()
        time.sleep(2)
        return self.init_driver()


# 全局访问函数
def get_driver():
    """获取驱动实例"""
    return AppiumDriver().get_driver()


def quit_driver():
    """退出驱动"""
    AppiumDriver().quit_driver()