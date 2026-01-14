"""
页面基类
封装通用的页面操作方法
"""
import os

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.actions.interaction import POINTER_TOUCH
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from loguru import logger
import time
from typing import Optional, Tuple, Union
from common.excel_utils import get_excel_utils
from common.appium_driver import get_driver


class BasePage:
    def __init__(self, page_name=None):
        """
        初始化页面基类

        Args:
            page_name: 页面名称，对应Excel中的工作表名称
        """
        self.driver = get_driver()
        self.page_name = page_name

        if page_name:
            self.excel_utils = get_excel_utils(sheet_name=page_name)
        else:
            # 如果没有指定page_name，使用默认的Excel工具
            self.excel_utils = get_excel_utils()

        # 定位方法映射
        self.locator_map = {
            "accessibility id": AppiumBy.ACCESSIBILITY_ID,
            "Accessibility id": AppiumBy.ACCESSIBILITY_ID,
            "id": AppiumBy.ID,
            "xpath": AppiumBy.XPATH,
            "class name": AppiumBy.CLASS_NAME,
            "name": AppiumBy.NAME,
            "ios predicate": AppiumBy.IOS_PREDICATE,
            "ios class chain": AppiumBy.IOS_CLASS_CHAIN,
            "坐标": "coordinates",  # 特殊处理
        }

        # 默认等待时间
        self.timeout = 10
        self.poll_frequency = 0.5

    def get_element_info(self, element_alias: str) -> dict:
        """
        根据元素别称获取元素信息

        Args:
            element_alias: 元素别称

        Returns:
            dict: 元素信息字典
        """
        element_info = self.excel_utils.get_element_by_alias(element_alias)
        if not element_info:
            logger.error(f"在页面 '{self.page_name}' 中未找到元素别称: {element_alias}")
            raise ValueError(f"未找到元素别称: {element_alias}")
        return element_info

    def _get_locator(self, element_alias: str) -> Tuple[str, str]:
        """
        根据元素别称获取定位器

        Args:
            element_alias: 元素别称

        Returns:
            tuple: (by, value) 定位方式和值
        """
        element_info = self.get_element_info(element_alias)

        locator_method = element_info.get("定位方法", "").strip()
        locator_value = element_info.get("定位内容", "").strip()

        if not locator_method or not locator_value:
            logger.error(f"元素 '{element_alias}' 的定位信息不完整")
            logger.error(f"定位方法: {locator_method}, 定位内容: {locator_value}")
            raise ValueError(f"元素 '{element_alias}' 的定位信息不完整")

        # 处理坐标定位
        if locator_method == "坐标" or locator_method.lower() == "coordinates":
            x_coord = element_info.get("x坐标")
            y_coord = element_info.get("y坐标")
            if x_coord is not None and y_coord is not None:
                return "coordinates", (int(x_coord), int(y_coord))
            else:
                logger.error(f"元素 '{element_alias}' 的坐标信息不完整")
                raise ValueError(f"元素 '{element_alias}' 的坐标信息不完整")

        # 获取标准的定位方式
        by = self.locator_map.get(locator_method)
        if not by:
            logger.error(f"不支持的定位方法: {locator_method}")
            raise ValueError(f"不支持的定位方法: {locator_method}")

        return by, locator_value

    def find_element(self, element_alias: str, timeout: int = None) -> any:
        """
        查找元素

        Args:
            element_alias: 元素别称
            timeout: 超时时间

        Returns:
            WebElement: 找到的元素
        """
        timeout = timeout or self.timeout
        by, value = self._get_locator(element_alias)

        try:
            if by == "coordinates":
                # 坐标点击不需要查找元素
                return None

            logger.info(f"查找元素: {element_alias}, 定位方式: {by}, 值: {value}")

            wait = WebDriverWait(self.driver, timeout, self.poll_frequency)
            element = wait.until(EC.presence_of_element_located((by, value)))

            # 滚动到元素可见
            self.driver.execute_script("mobile: scroll", {"element": element, "toVisible": True})

            return element

        except TimeoutException:
            logger.error(f"查找元素超时: {element_alias}")
            raise
        except Exception as e:
            logger.error(f"查找元素失败: {element_alias}, 错误: {e}")
            raise

    def click(self, element_alias: str, timeout: int = None ,max_retries: int = 3, retry_delay: float = 1.0):
        """
        点击元素

        Args:
            element_alias: 元素别称
            timeout: 超时时间
            max_retries: 最大重试次数
            retry_delay: 重试间隔（秒）
        """
        logger.info(f"开始点击元素：{element_alias}，最大重试次数：{max_retries}")

        last_exception = None

        for attempt in range(max_retries):
            try:
                logger.info(f"第{attempt+1}次尝试点击：{element_alias}")

                by, value = self._get_locator(element_alias)

                if by == "coordinates":
                    # 坐标点击
                    x, y = value
                    logger.info(f"坐标点击：{element_alias}, 坐标：({x}, {y})")

                    # 方法1：使用新的W3C Actions
                    actions = ActionBuilder(self.driver)
                    pointer_input = PointerInput(POINTER_TOUCH, "touch")
                    actions.pointer_action = pointer_input
                    actions.pointer_action.move_to_location(x, y)
                    actions.pointer_action.click()
                    actions.perform()

                    # 或方法2：使用简单的tap方法
                    # self.driver.tap([(x, y)])

                else:
                    # 元素点击
                    element = self.find_element(element_alias, timeout)
                    if element:
                        logger.info(f"点击元素：{element_alias}")
                        element.click()
            except Exception as e:
                last_exception = e
                logger.warning(f"第{attempt+1}次点击失败{str(e)[:100]}")

                if attempt < max_retries-1:
                    wait_time = retry_delay * (attempt+1)#指数退避
                    logger.info(f"等待{wait_time:1f}秒后重试")
                    time.sleep(wait_time)
        #所有重试都失败
        logger.error(f"点击元素失败{element_alias},已重试{max_retries}次")
        if last_exception:
            raise last_exception
        else:
            raise Exception(f"无法点击元素：{element_alias}")

    def smart_click(self, element_alias, max_attempts=3, delay_between_attempts=2):
        """智能点击元素，带重试机制"""

        for attempt in range(max_attempts):
            try:
                logger.info(f"第{attempt + 1}次尝试点击: {element_alias}")

                # 检查元素是否存在
                if self.is_displayed(element_alias):
                    self.click(element_alias)
                    logger.info(f"✅ 点击成功: {element_alias}")
                    return True
                else:
                    logger.warning(f"元素不可见: {element_alias}")

            except Exception as e:
                logger.error(f"点击失败: {e}")

            # 如果不是最后一次尝试，等待后重试
            if attempt < max_attempts - 1:
                logger.info(f"等待{delay_between_attempts}秒后重试...")
                time.sleep(delay_between_attempts)

        logger.error(f"❌ 无法点击元素: {element_alias}")
        return False

    def send_keys(self, element_alias: str, text: str, timeout: int = None):
        """
        输入文本

        Args:
            element_alias: 元素别称
            text: 要输入的文本
            timeout: 超时时间
        """
        element = self.find_element(element_alias, timeout)
        if element:
            logger.info(f"向元素 '{element_alias}' 输入文本: {text}")
            element.clear()
            element.send_keys(text)

    def get_text(self, element_alias: str, timeout: int = None) -> str:
        """
        获取元素文本

        Args:
            element_alias: 元素别称
            timeout: 超时时间

        Returns:
            str: 元素文本
        """
        element = self.find_element(element_alias, timeout)
        if element:
            text = element.text
            logger.info(f"获取元素 '{element_alias}' 的文本: {text}")
            return text
        return ""

    def is_displayed(self, element_alias: str, timeout: int = None) -> bool:
        """
        判断元素是否可见

        Args:
            element_alias: 元素别称
            timeout: 超时时间

        Returns:
            bool: 是否可见
        """
        try:
            element = self.find_element(element_alias, timeout)
            return element.is_displayed() if element else False
        except:
            return False

    def wait_for_element(self, element_alias: str, timeout: int = 10) -> bool:
        """
        等待元素出现

        Args:
            element_alias: 元素别称
            timeout: 超时时间

        Returns:
            bool: 是否找到元素
        """
        try:
            self.find_element(element_alias, timeout)
            return True
        except:
            return False

    def swipe(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: int = 1000):
        """
        滑动操作 - 使用新的Appium 2.0 API
        """
        logger.info(f"滑动: ({start_x}, {start_y}) -> ({end_x}, {end_y})")

        # 使用Appium 2.0的W3C Actions协议
        actions = ActionChains(self.driver)
        actions.w3c_actions = ActionBuilder(self.driver, mouse=PointerInput(interaction.POINTER_TOUCH, "touch"))
        actions.w3c_actions.pointer_action.move_to_location(start_x, start_y)
        actions.w3c_actions.pointer_action.pointer_down()
        actions.w3c_actions.pointer_action.pause(duration / 1000)
        actions.w3c_actions.pointer_action.move_to_location(end_x, end_y)
        actions.w3c_actions.pointer_action.pointer_up()
        actions.perform()

    def swipe_up(self, duration: int = 1000):
        """向上滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.5
        start_y = size['height'] * 0.8
        end_x = size['width'] * 0.5
        end_y = size['height'] * 0.2
        self.swipe(start_x, start_y, end_x, end_y, duration)

    def swipe_down(self, duration: int = 1000):
        """向下滑动"""
        size = self.driver.get_window_size()
        start_x = size['width'] * 0.5
        start_y = size['height'] * 0.2
        end_x = size['width'] * 0.5
        end_y = size['height'] * 0.8
        self.swipe(start_x, start_y, end_x, end_y, duration)

    def take_screenshot(self, name: str = None):
        """
        截图

        Args:
            name: 截图名称
        """
        if not name:
            name = f"screenshot_{int(time.time())}.png"

        screenshot_dir = "screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        screenshot_path = os.path.join(screenshot_dir, name)

        self.driver.save_screenshot(screenshot_path)
        logger.info(f"截图已保存: {screenshot_path}")
        return screenshot_path

    def get_element_center(self, element_alias: str) -> Optional[Tuple[int, int]]:
        """
        获取元素中心坐标

        Args:
            element_alias: 元素别称

        Returns:
            tuple: (x, y) 坐标
        """
        element_info = self.get_element_info(element_alias)
        x_coord = element_info.get("x坐标")
        y_coord = element_info.get("y坐标")

        if x_coord is not None and y_coord is not None:
            return int(x_coord), int(y_coord)

        # 如果Excel中没有坐标，尝试获取元素的位置
        try:
            element = self.find_element(element_alias)
            if element:
                location = element.location
                size = element.size
                center_x = location['x'] + size['width'] / 2
                center_y = location['y'] + size['height'] / 2
                return int(center_x), int(center_y)
        except:
            pass

        return None