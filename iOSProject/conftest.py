"""
pytest配置文件
定义全局fixture和钩子函数
"""
import pytest
import allure
from loguru import logger
import sys
import os
from datetime import datetime
from common.appium_driver import AppiumDriver

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def pytest_addoption(parser):
    """添加命令行选项"""
    parser.addoption(
        "--appium-server",
        action="store",
        default="http://192.168.30.173:4723",
        help="Appium服务器地址"
    )
    parser.addoption(
        "--platform-version",
        action="store",
        default="18.7.3",
        help="iOS平台版本"
    )
    parser.addoption(
        "--device-name",
        action="store",
        default="iPhone",
        help="设备名称"
    )
    parser.addoption(
        "--bundle-id",
        action="store",
        default="com.welxapp.teamiu",
        help="应用Bundle ID"
    )


@pytest.fixture(scope="session", autouse=True)
def setup_logging():
    """设置日志"""
    # 创建logs目录
    logs_dir = "logs"
    os.makedirs(logs_dir, exist_ok=True)

    # 配置loguru
    log_file = os.path.join(logs_dir, f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    logger.remove()  # 移除默认处理器

    # 添加控制台输出
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )

    # 添加文件输出
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days"
    )

    logger.info("=" * 50)
    logger.info("测试开始")
    logger.info("=" * 50)

    yield

    logger.info("=" * 50)
    logger.info("测试结束")
    logger.info("=" * 50)


@pytest.fixture(scope="session")
def appium_driver(request):
    """
    全局Appium驱动fixture
    整个测试会话只启动一次
    """
    # 从命令行参数获取配置
    capabilities = {
        "platformName": "iOS",
        "platformVersion": request.config.getoption("--platform-version"),
        "deviceName": request.config.getoption("--device-name"),
        "automationName": "XCUITest",
        "bundleId": request.config.getoption("--bundle-id"),
        "noReset": True,
        "newCommandTimeout": 300,
    }

    # 设置环境变量
    os.environ["APPIUM_SERVER"] = request.config.getoption("--appium-server")

    driver = None
    try:
        # 初始化驱动
        driver_instance = AppiumDriver()
        driver = driver_instance.init_driver(capabilities)

        yield driver

    except Exception as e:
        logger.error(f"驱动初始化失败: {e}")
        raise

    finally:
        # 测试结束后退出驱动
        if driver:
            driver_instance.quit_driver()


@pytest.fixture(scope="function")
def driver(appium_driver):
    """
    测试函数级别的驱动fixture
    确保每个测试函数都有干净的驱动状态
    """
    yield appium_driver

    # 每个测试函数执行后，可以添加清理操作
    # 例如：回到首页、清除数据等


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    获取测试结果并附加到allure报告
    """
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        # 测试失败时截图
        try:
            from common.appium_driver import get_driver
            driver = get_driver()
            if driver:
                # 创建screenshots目录
                os.makedirs("screenshots", exist_ok=True)

                # 截图
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                screenshot_name = f"{item.name}_{timestamp}.png"
                screenshot_path = os.path.join("screenshots", screenshot_name)
                driver.save_screenshot(screenshot_path)

                # 附加到allure报告
                with open(screenshot_path, "rb") as f:
                    allure.attach(f.read(), name="失败截图", attachment_type=allure.attachment_type.PNG)

                logger.info(f"测试失败，已截图: {screenshot_path}")
        except Exception as e:
            logger.error(f"截图失败: {e}")


def pytest_configure(config):
    """pytest配置"""
    # 设置allure环境变量
    os.makedirs("reports/allure-results", exist_ok=True)

    # 添加环境信息
    config._metadata = {
        "测试框架": "Appium + pytest",
        "平台": "iOS",
        "项目": "iOS真机自动化测试",
        "测试人员": "自动化测试团队"
    }


def pytest_html_report_title(report):
    """HTML报告标题"""
    report.title = "iOS自动化测试报告"


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    """测试会话结束时执行"""
    logger.info(f"测试会话结束，退出状态码: {exitstatus}")

    # 生成allure报告
    if os.path.exists("reports/allure-results"):
        try:
            import subprocess
            subprocess.run(["allure", "generate", "reports/allure-results", "-o", "reports/allure-report", "--clean"],
                           capture_output=True, text=True)
            logger.info("Allure报告已生成")
        except Exception as e:
            logger.error(f"生成Allure报告失败: {e}")