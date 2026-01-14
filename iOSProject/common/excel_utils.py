"""
Excel操作工具类
专门处理welx元素库.xlsx文件格式
"""
import os
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter
from loguru import logger
import json


class ExcelUtils:
    def __init__(self, file_path=None, sheet_name=None):
        """
        初始化Excel工具

        Args:
            file_path: Excel文件路径，默认为data/welx元素库.xlsx
            sheet_name: 工作表名称
        """
        if file_path is None:
            # 获取项目根目录
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            file_path = os.path.join(base_dir, "data", "welx元素库.xlsx")

        self.file_path = file_path
        self.sheet_name = sheet_name
        self.wb = None
        self.ws = None
        self.headers = []

        if os.path.exists(file_path):
            self.load_workbook()
        else:
            logger.error(f"Excel文件不存在: {file_path}")
            raise FileNotFoundError(f"Excel文件不存在: {file_path}")

    def load_workbook(self):
        """加载工作簿"""
        try:
            self.wb = load_workbook(self.file_path)

            # 如果指定了sheet_name，则加载该sheet
            if self.sheet_name:
                if self.sheet_name in self.wb.sheetnames:
                    self.ws = self.wb[self.sheet_name]
                else:
                    logger.warning(f"工作表 '{self.sheet_name}' 不存在，使用第一个工作表")
                    self.ws = self.wb.active
                    self.sheet_name = self.ws.title
            else:
                # 使用活动工作表
                self.ws = self.wb.active
                self.sheet_name = self.ws.title

            # 读取表头（第一行）
            self.headers = []
            for cell in self.ws[1]:
                if cell.value:
                    self.headers.append(str(cell.value).strip())
                else:
                    break

            logger.info(f"成功加载Excel文件: {self.file_path}, 工作表: {self.sheet_name}")
            logger.info(f"表头: {self.headers}")

        except Exception as e:
            logger.error(f"加载Excel文件失败: {e}")
            raise

    def get_sheet_names(self):
        """获取所有工作表名称"""
        if self.wb:
            return self.wb.sheetnames
        return []

    def get_all_elements(self, sheet_name=None):
        """
        获取指定工作表的所有元素信息

        Args:
            sheet_name: 工作表名称，如果为None则使用当前工作表

        Returns:
            list: 元素字典列表
        """
        if sheet_name and sheet_name != self.sheet_name:
            self.switch_sheet(sheet_name)

        elements = []
        max_row = self.ws.max_row

        if max_row <= 1:
            logger.warning(f"工作表 '{self.sheet_name}' 没有数据")
            return elements

        for row in range(2, max_row + 1):
            element_data = {}
            for col, header in enumerate(self.headers, start=1):
                cell_value = self.ws.cell(row=row, column=col).value
                element_data[header] = cell_value

            # 只添加有元素别称的行
            if element_data.get("元素别称"):
                elements.append(element_data)

        logger.info(f"从工作表 '{self.sheet_name}' 获取到 {len(elements)} 个元素")
        return elements

    def get_element_by_alias(self, alias, sheet_name=None):
        """
        根据元素别称获取元素信息

        Args:
            alias: 元素别称
            sheet_name: 工作表名称

        Returns:
            dict: 元素信息字典
        """
        if sheet_name and sheet_name != self.sheet_name:
            self.switch_sheet(sheet_name)

        max_row = self.ws.max_row

        for row in range(2, max_row + 1):
            alias_cell = self.ws.cell(row=row, column=1).value  # 第一列是元素别称
            if alias_cell == alias:
                element_data = {}
                for col, header in enumerate(self.headers, start=1):
                    cell_value = self.ws.cell(row=row, column=col).value
                    element_data[header] = cell_value

                logger.debug(f"找到元素 '{alias}': {element_data}")
                return element_data

        logger.warning(f"未找到元素别称为 '{alias}' 的元素")
        return None

    def switch_sheet(self, sheet_name):
        """切换到指定工作表"""
        if sheet_name in self.wb.sheetnames:
            self.ws = self.wb[sheet_name]
            self.sheet_name = sheet_name
            # 重新读取表头
            self.headers = []
            for cell in self.ws[1]:
                if cell.value:
                    self.headers.append(str(cell.value).strip())
                else:
                    break
            logger.info(f"已切换到工作表: {sheet_name}")
        else:
            logger.error(f"工作表 '{sheet_name}' 不存在")
            raise ValueError(f"工作表 '{sheet_name}' 不存在")

    def update_element(self, alias, data, sheet_name=None):
        """
        更新元素信息

        Args:
            alias: 元素别称
            data: 要更新的数据字典
            sheet_name: 工作表名称
        """
        if sheet_name and sheet_name != self.sheet_name:
            self.switch_sheet(sheet_name)

        element = self.get_element_by_alias(alias)
        if not element:
            logger.warning(f"要更新的元素 '{alias}' 不存在")
            return False

        # 找到元素所在行
        max_row = self.ws.max_row
        target_row = None

        for row in range(2, max_row + 1):
            if self.ws.cell(row=row, column=1).value == alias:
                target_row = row
                break

        if not target_row:
            logger.error(f"未找到元素 '{alias}' 的行")
            return False

        # 更新数据
        for header, value in data.items():
            if header in self.headers:
                col_index = self.headers.index(header) + 1
                self.ws.cell(row=target_row, column=col_index, value=value)

        # 保存
        self.save()
        logger.info(f"已更新元素 '{alias}' 的数据")
        return True

    def save(self, file_path=None):
        """保存工作簿"""
        save_path = file_path or self.file_path
        try:
            self.wb.save(save_path)
            logger.info(f"Excel文件已保存: {save_path}")
        except Exception as e:
            logger.error(f"保存Excel文件失败: {e}")
            raise

    def get_all_sheets_elements(self):
        """获取所有工作表的元素信息"""
        all_elements = {}
        original_sheet = self.sheet_name

        for sheet in self.get_sheet_names():
            self.switch_sheet(sheet)
            elements = self.get_all_elements()
            all_elements[sheet] = elements

        # 切换回原始工作表
        if original_sheet in self.wb.sheetnames:
            self.switch_sheet(original_sheet)

        return all_elements


# 全局Excel工具实例
_excel_utils = None


def get_excel_utils(file_path=None, sheet_name=None):
    """
    获取Excel工具实例（单例模式）

    Returns:
        ExcelUtils: Excel工具实例
    """
    global _excel_utils
    if _excel_utils is None:
        _excel_utils = ExcelUtils(file_path, sheet_name)
    elif file_path and file_path != _excel_utils.file_path:
        _excel_utils = ExcelUtils(file_path, sheet_name)
    elif sheet_name and sheet_name != _excel_utils.sheet_name:
        _excel_utils.switch_sheet(sheet_name)

    return _excel_utils