"""
Discover页面对象
对应Excel中的Discover工作表
"""
import time

from common.base_page import BasePage
from loguru import logger


class DiscoverPage(BasePage):
    def __init__(self):
        """初始化Discover页面"""
        super().__init__("Discover")
        logger.info("初始化Discover页面")

    def click_discover(self):
        """点击discover元素"""
        self.click("Discover")
        logger.info("点击discover")

    def click_chat(self):
        self.click("Chat")
        logger.info("切换至chat页面")

    def click_call_her(self):
        """点击call_her元素"""
        is_visible = self.is_displayed("Call_her")
        if is_visible:
            self.click("Call_her")
            logger.info("点击call_her")
        else:
            logger.error("call_her未存在")

    def click_crush_close(self):
        """检查是否有弹窗并关闭"""
        is_visible = self.is_displayed("call_her_flag")
        if is_visible:
            self.click("crush_close")
            logger.info("点击crush_close")

    def click_like_me(self):
        """点击like me"""
        self.smart_click("like_me")
        logger.info("点击like me")

    def click_like_me_close(self):
        """退出like me"""
        is_visible = self.is_displayed("discover_flag")
        if is_visible:
            logger.error("进入like me失败")
        else:
            self.smart_click("like_me_close")
            logger.info("退出like me")

    def click_check_in(self):
        """点击check_in元素"""
        self.click("check_in")
        logger.info("点击check_in")

    def click_check_out(self):
        """退出check_in"""
        is_visible = self.is_displayed("check_in_ok")
        if is_visible:
            self.click("check_in_ok")
        else:
            self.click("check_in_close")
        logger.info("退出check_in")

    def click_address1(self):
        """点击address1元素"""
        self.click("address1")
        logger.info("点击address1")

    def click_first_buy(self):
        """点击first_buy元素"""
        self.click("first_buy")
        logger.info("点击first_buy")

    def click_first_button(self):
        """点击first button"""
        is_visible = self.is_displayed("first_button")
        if is_visible:
            self.click("first_button")
            logger.info("点击first_button")
        else:
            logger.error("拉起first_button失败")

    def click_first_cancel(self):
        is_visible = self.is_displayed("first_cancel")
        if is_visible:
            self.click("first_cancel")
            logger.info("关闭首充")

    # def click_commodity1(self):
    #     """点击Commodity1元素"""
    #     self.click("Commodity1")
    #     logger.info("点击Commodity1")

    def click_commodity2(self):
        """点击Commodity2元素"""
        self.click("commodity2")
        logger.info("点击commodity2")

    def click_commodity3(self):
        """点击Commodity3"""
        self.click("commodity3")
        logger.info("点击commodity3")

    def click_commodity4(self):
        """点击Commodity4"""
        self.click("commodity4")
        logger.info("点击commodity4")

    def click_commodity5(self):
        """点击Commodity5"""
        self.click("commodity5")
        logger.info("点击commodity5")

    def click_commodity6(self):
        """点击Commodity6"""
        self.click("commodity6")
        logger.info("点击commodity6")

    def click_commodity7(self):
        """点击Commodity7"""
        self.click("commodity7")
        logger.info("点击commodity7")

    def click_customer_service(self):
        """点击Customer_server元素"""
        self.click("Customer_server")
        logger.info("点击Customer_server")

    def click_customer_service_close(self):
        """关闭Customer_server"""
        is_visible = self.is_displayed("discover_flag")
        if is_visible:
            logger.error("跳转失败")
        else:
            self.click("close")
            logger.info("关闭成功")

    def click_store(self):
        """点击store"""
        self.click("store")
        logger.info("点击store")

    def click_apple_pay(self):
        """点击Apple Pay"""
        is_visible = self.is_displayed("Apple_Pay")
        if is_visible:
            self.click("Apple_pay")
            logger.info("点击选择apple_pay")

    def click_card(self):
        """点击Card"""
        is_visible = self.is_displayed("Card")
        if is_visible:
            self.click("点击选择Card")

    def click_app_store(self):
        """点击app_store"""
        is_visible = self.is_displayed("App_store")
        if is_visible:
            self.click("App_store")
            logger.info("点击选择App_store")

    def click_usdt(self):
        """点击USDT"""
        is_visible = self.is_displayed("USDT")
        if is_visible:
            self.click("USDT")
            logger.info("点击选择USDT")

    def click_pay_method_close(self):
        """点击pay_method_close"""
        is_visible = self.is_displayed("pay_method_close")
        if is_visible:
            self.click("pay_method_close")
            logger.info("点击pay_method_close")

    def click_continue(self):
        """点击continue"""
        is_visible = self.is_displayed("Continue")
        if is_visible:
            self.click("Continue")
            logger.info("点击Continue")

    def click_pay(self):
        """点击pay"""
        is_visible = self.is_displayed("pay")
        if is_visible:
            self.click("pay")
            logger.info("点击pay")

    def click_pay_close(self):
        is_visible = self.is_displayed("pay_close")
        if is_visible:
            self.click("pay_close")
            logger.info("点击pay_close")

    def click_pay_failed(self):
        """点击pay_failed"""
        is_visible = self.is_displayed("pay_failed")
        if is_visible:
            self.click("pay_failed")
            logger.info("点击pay_failed")

    def click_pay2(self):
        """点击pay2（Apple_Pay、Card、USDT）"""
        is_visible = self.is_displayed("pay2")
        if is_visible:
            self.click("pay2")
            logger.info("点击pay2")

    def is_discover_visible(self) -> bool:
        """检查discover_flag是否可见"""
        is_visible = self.is_displayed("discover_flag")
        logger.info(f"discover_flag是否可见: {is_visible}")
        return is_visible

    def wait_for_discover(self, timeout: int = 10) -> bool:
        """等待discover_flag出现"""
        logger.info(f"等待discover_flag出现，超时时间: {timeout}秒")
        return self.wait_for_element("discover_flag", timeout)

    def get_discover_text(self) -> str:
        """获取discover_flag的文本"""
        text = self.get_text("discover_flag")
        logger.info(f"discover_flag文本: {text}")
        return text

    def get_like_me_text(self) -> str:
        """获取like me页面的文本"""
        text = self.get_text("like_me_flag")
        logger.info(f"like_me_flag: {text}")
        return text

    def take_discover_screenshot(self):
        """对discover页面截图"""
        return self.take_screenshot("discover_page.png")


    def return_to_discover(self):
        """返回Discover页面"""
        max_retries = 3

        for attempt in range(max_retries):
            try:
                # 检查是否已在Discover页面
                if self.is_displayed("discover_flag"):
                    logger.info("✅ 已在Discover页面")
                    return True

                logger.info(f"第{attempt + 1}次尝试返回Discover页面")

                # 尝试点击底部导航的Discover
                if self.is_displayed("tab_discover"):
                    self.click("tab_discover")
                    time.sleep(2)
                    continue

                # 尝试点击返回按钮
                if self.is_displayed("back_button"):
                    self.click("back_button")
                    time.sleep(2)
                    continue

                # 尝试物理返回（Home键）
                self.driver.back()
                time.sleep(2)

            except Exception as e:
                logger.warning(f"返回Discover失败: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)

        logger.error("❌ 无法返回Discover页面")
        return False