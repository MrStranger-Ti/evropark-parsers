from typing import Any
from xml.etree.ElementTree import Element

from instrument.src.abstract.manager import Formatter
from instrument.src.utils.formatting import clear_html_entity


class ConstantFieldsFormatter(Formatter):
    def format(self, value: Any) -> dict[str, Any]:
        return {
            "available": "под заказ",
            "unit": "шт",
            "nds": "20",
        }


class SKUFormatter(Formatter):
    formatting_field = "sku"

    def format(self, value: str) -> dict[str, Any]:
        return {self.formatting_field: value + "I"}


class CategoryFormatter(Formatter):
    formatting_field = "categoryId"
    PARENT_FIELD = "parentId"
    FORMATTED_FIELD_NAME = "category"

    def is_root_category(self, category: Any) -> bool:
        if isinstance(category, dict) and category.get("parentId") is None:
            return True
        return False

    def get_root_category(self, category_id: str) -> dict[str, Any]:
        categories = self.context["categories"]
        root_category = None
        while self.is_root_category(root_category) is None:
            for category in categories:
                if category.get(self.PARENT_FIELD) == category_id:
                    root_category = category

        return root_category

    def format(self, value: str) -> dict[str, Any]:
        return {self.FORMATTED_FIELD_NAME: self.get_root_category(category_id=value)}


class ImagesFormatter(Formatter):
    formatting_field = "images"
    FORMATTED_IMAGES_FIELD = "images"

    def format(self, value: list[Element]) -> dict[str, Any]:
        return {
            self.FORMATTED_IMAGES_FIELD: ",".join(
                picture_element.text for picture_element in value or []
            )
        }


class NecessaryFieldsFormatter(Formatter):
    formatting_field = "params"
    FIELDS_MAPPING = {
        "brand": "Бренд",
        "length": "Длина в упаковке",
        "width": "Ширина в упаковке",
        "height": "Высота в упаковке",
        "weight": "Вес",
        "country": "Страна производства",
        "name": "Наименование",
        "barcode": "Штрихкод",
    }
    HTML_FORMATTED_UNESCAPE_FIELDS = ["description"]

    def format(self, value: list[Element]) -> dict[str, Any]:
        necessary_data = {}
        for element in value:
            param_name = element.get("name")
            for (
                necessary_field,
                necessary_field_mapping,
            ) in self.FIELDS_MAPPING.items():
                if necessary_field_mapping in param_name:
                    necessary_data[necessary_field] = clear_html_entity(element.text)
                    break

        return necessary_data


class SizeFormatter(Formatter):
    formatting_field = "params"
    FIELDS_MAPPINGS = {
        "length": "Длина в упаковке",
        "width": "Ширина в упаковке",
        "height": "Высота в упаковке",
    }

    def format(self, value: Any) -> dict[str, Any]:
        size_data = {}
        for element in value:
            param_name = element.get("name")
            for (
                size_field,
                size_field_mapping,
            ) in self.FIELDS_MAPPINGS.items():
                if size_field_mapping in param_name and element.get("unit") != "мм":
                    size_data[size_field] = self.convert_size_to_centimeters(
                        element.text
                    )
                    break

        return size_data

    def convert_size_to_centimeters(self, value: str) -> str:
        if value.isdigit():
            return str(int(value) * 10)
        return value


class CharacteristicsFormatter(Formatter):
    formatting_field = "params"
    FORMATTED_CHARACTERISTICS_FIELD = "characteristics"
    EXCLUDE_CHARACTERISTICS_FIELDS = [
        "Ссылка на сертификат",
        "Id товара со старого сайта",
        "Сертификат соответствия",
        "Тип скидки",
    ]

    def format(self, value: list[Element]) -> dict[str, list[str]]:
        return {
            self.FORMATTED_CHARACTERISTICS_FIELD: ";".join(
                f"{element.get('name')}|{element.text}"
                for element in value
                if element.text not in self.EXCLUDE_CHARACTERISTICS_FIELDS
            )
        }
