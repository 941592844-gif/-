"""
Discover页面测试用例
"""
import time

import pytest
import allure
from loguru import logger
from selenium.webdriver.support.wait import WebDriverWait

from pages.discover_page import DiscoverPage
from common.appium_driver import get_driver, quit_driver


@allure.epic("iOS应用自动化测试")
@allure.feature("Discover页面测试")
class TestDiscover:
    """Discover页面测试类"""

    # @classmethod
    # @pytest.fixture(scope="class", autouse=True)
    # def setup_class(cls):
    #     """测试类初始化"""
    #     logger.info("开始Discover页面测试")
    #     cls.driver = get_driver()
    #     cls.discover_page = DiscoverPage()
    #     yield
    #     logger.info("Discover页面测试结束")
    #
    # @pytest.fixture(autouse=True)
    # def setup_method(self):
    #     """每个测试方法前执行"""
    #     logger.info("开始执行测试方法")
    #     # 可以在这里添加回到Discover页面的操作
    #     # self.discover_page.click_chat()
    #     # self.discover_page.click_discover()
    #     yield
    #     logger.info("测试方法执行结束")
    def setup_class(self):
        """测试类初始化 - 普通方法，不是fixture"""
        from pages.discover_page import DiscoverPage
        from common.appium_driver import get_driver

        logger.info("开始Discover页面测试")
        self.driver = get_driver()
        self.discover_page = DiscoverPage()

        # 等待应用加载
        time.sleep(3)

        # 截图记录初始状态
        self.driver.save_screenshot("initial_state.png")
        logger.info("Discover页面测试初始化完成")

    def teardown_class(self):
        """测试类清理"""
        from common.appium_driver import quit_driver
        quit_driver()
        logger.info("Discover页面测试结束")

    def setup_method(self):
        """每个测试方法前执行"""
        logger.info("开始执行测试方法")
        try:
            # 检查当前是否在Discover页面
            if self.discover_page.is_displayed("discover_flag"):
                logger.info("✅ 当前已在Discover页面")
            else:
                logger.warning("⚠️ 不在Discover页面，尝试返回")
                # 尝试返回Discover页面
                self.discover_page.return_to_discover()
        except Exception as e:
            logger.warning(f"检查页面状态失败: {e}")
            # 继续执行测试

        # 可以添加其他初始化操作，如清除缓存、重置状态等

    def teardown_method(self):
        """每个测试方法后执行"""
        logger.info("测试方法执行结束")

    # @allure.story("发现页面基本功能")
    # @allure.title("测试Discover页面是否正常显示")
    # def test_discover_page_display(self):
    #     """测试Discover页面是否正常显示"""
    #     with allure.step("等待Discover页面加载"):
    #         assert self.discover_page.wait_for_discover(), "Discover页面加载失败"
    #
    #     with allure.step("检查Discover页面元素"):
    #         assert self.discover_page.is_discover_visible(), "Discover页面不可见"
    #
    #     with allure.step("截图验证"):
    #         screenshot = self.discover_page.take_discover_screenshot()
    #         allure.attach.file(screenshot, name="discover_page", attachment_type=allure.attachment_type.PNG)

    @allure.story("discover页面")
    @allure.title("测试点击like me")
    def test_discover_page_like_me(self):
        """测试能否正常跳转like me"""
        with allure.step("点击like me"):
            self.discover_page.click_like_me()
            time.sleep(1)
            text = self.discover_page.get_like_me_text()
            logger.info(f"like_me: {text}")
            assert text,"Like me"
        with allure.step("退出like me"):
            self.discover_page.click_like_me_close()
            time.sleep(1)
            text = self.discover_page.get_discover_text()
            logger.info(f"like_me: {text}")
            assert text,"Popular"

    # @allure.story("发现页面点击操作")
    # @allure.title("测试Discover页面点击功能")
    # def test_click_discover_elements(self):
    #     """测试Discover页面点击功能"""
    #     with allure.step("点击discover"):
    #         self.discover_page.click_discover()
    #
    #     with allure.step("点击check_in"):
    #         self.discover_page.click_check_in()
    #
    #     with allure.step("返回Discover页面"):
    #         # 这里添加返回操作
    #         pass
    #
    # @allure.story("发现页面文本验证")
    # @allure.title("测试Discover页面文本内容")
    # def test_discover_text(self):
    #     """测试Discover页面文本内容"""
    #     with allure.step("获取discover_flag文本"):
    #         text = self.discover_page.get_discover_text()
    #         logger.info(f"获取到的文本: {text}")
    #
    #     with allure.step("验证文本内容"):
    #         assert text, "文本内容为空"
    #         # 可以根据实际需求添加更具体的断言
    #         # assert "Discover" in text, f"文本不包含'Discover': {text}"
    #
    # @allure.story("发现页面坐标点击")
    # @allure.title("测试坐标点击功能")
    # def test_coordinate_click(self):
    #     """测试坐标点击功能"""
    #     with allure.step("获取first_buy坐标"):
    #         coordinates = self.discover_page.get_element_center("first_buy")
    #
    #     if coordinates:
    #         with allure.step("执行坐标点击"):
    #             x, y = coordinates
    #             self.discover_page.click("first_buy")
    #             logger.info(f"点击坐标: ({x}, {y})")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--alluredir=reports/allure-results"])