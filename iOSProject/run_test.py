"""
测试运行脚本
可以指定运行特定的测试用例
"""
import sys
import os
import argparse
import subprocess
from datetime import datetime


def run_tests(test_path=None, test_mark=None, html_report=True, allure_report=True):
    """
    运行测试

    Args:
        test_path: 测试路径，可以是文件或目录
        test_mark: 测试标记
        html_report: 是否生成HTML报告
        allure_report: 是否生成Allure报告
    """
    # 创建报告目录
    os.makedirs("reports", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)

    # 构建pytest命令
    cmd = [sys.executable, "-m", "pytest", "-v"]

    if test_path:
        cmd.append(test_path)

    if test_mark:
        cmd.extend(["-m", test_mark])

    if html_report:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_file = f"reports/report_{timestamp}.html"
        cmd.extend([f"--html={html_file}", "--self-contained-html"])

    if allure_report:
        cmd.append("--alluredir=reports/allure-results")

    # 添加其他选项
    cmd.extend([
        "--reruns", "2",
        "--reruns-delay", "2",
        "--tb=short"
    ])

    print(f"运行命令: {' '.join(cmd)}")
    print("=" * 50)

    # 运行测试
    result = subprocess.run(cmd)

    # 生成Allure报告
    if allure_report and result.returncode == 0:
        generate_allure_report()

    return result.returncode


def generate_allure_report():
    """生成Allure报告"""
    try:
        result = subprocess.run(
            ["allure", "generate", "reports/allure-results", "-o", "reports/allure-report", "--clean"],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print("Allure报告生成成功")
            print(f"报告位置: {os.path.abspath('reports/allure-report/index.html')}")
        else:
            print(f"Allure报告生成失败: {result.stderr}")

    except FileNotFoundError:
        print("未找到allure命令，请先安装Allure: https://docs.qameta.io/allure/")
    except Exception as e:
        print(f"生成Allure报告时出错: {e}")


def open_allure_report():
    """打开Allure报告"""
    report_path = os.path.abspath("reports/allure-report/index.html")
    if os.path.exists(report_path):
        import webbrowser
        webbrowser.open(f"file://{report_path}")
    else:
        print("Allure报告不存在，请先运行测试生成报告")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="iOS自动化测试运行器")
    parser.add_argument("test_path", nargs="?", help="测试路径（文件或目录）")
    parser.add_argument("--mark", "-m", help="运行指定标记的测试")
    parser.add_argument("--no-html", action="store_true", help="不生成HTML报告")
    parser.add_argument("--no-allure", action="store_true", help="不生成Allure报告")
    parser.add_argument("--open-report", action="store_true", help="运行后打开Allure报告")

    args = parser.parse_args()

    # 运行测试
    return_code = run_tests(
        test_path=args.test_path,
        test_mark=args.mark,
        html_report=not args.no_html,
        allure_report=not args.no_allure
    )

    # 打开报告
    if args.open_report:
        open_allure_report()

    return return_code


if __name__ == "__main__":
    sys.exit(main())