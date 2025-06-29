from typing import Any
from xml.etree.ElementTree import Element

from src.abstract.manager import Formatter
from src.utils.formatting import clear_html_entity


class ConstantFieldsFormatter(Formatter):
    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        return {
            "available": "под заказ",
            "unit": "шт",
            "nds": "20",
        }


class DefaultFieldsFormatter(Formatter):
    formatting_fields = [
        "vendor_code",
        "description",
        "url",
        "price",
    ]

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        return value


class SKUFormatter(Formatter):
    formatting_fields = ["sku"]
    FORMATTED_FIELD_NAME = "sku"

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        return {self.FORMATTED_FIELD_NAME: value + "I"}


class CategoryFormatter(Formatter):
    formatting_fields = ["categoryId"]
    CATEGORY_PARENT_FIELD = "parent_id"
    CATEGORY_NAME_FIELD = "name"
    FORMATTED_FIELD_NAME = "category"

    def is_root_category(self, category: dict[str, str]) -> bool:
        if category and category.get(self.CATEGORY_PARENT_FIELD) is None:
            return True
        return False

    def get_root_category_name(self, target_id: str) -> dict[str, Any]:
        categories = self.context["categories"]
        root_category = {}
        while not self.is_root_category(root_category):
            root_category = categories.get(target_id)
            if root_category:
                target_id = root_category.get(self.CATEGORY_PARENT_FIELD)
            else:
                break

        return root_category.get(self.CATEGORY_NAME_FIELD)

    def format(self, value: str) -> dict[str, Any]:
        return {self.FORMATTED_FIELD_NAME: self.get_root_category_name(target_id=value)}


class ImagesFormatter(Formatter):
    formatting_fields = ["images"]
    FORMATTED_IMAGES_FIELD = "images"

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        return {
            self.FORMATTED_IMAGES_FIELD: ",".join(
                picture_element.text for picture_element in value or []
            )
        }


class NecessaryFieldsFormatter(Formatter):
    formatting_fields = ["params"]
    FIELDS_MAPPING = {
        "vendor": "Бренд",
        "length": "Длина в упаковке",
        "width": "Ширина в упаковке",
        "height": "Высота в упаковке",
        "weight": "Вес",
        "country": "Страна производства",
        "name": "Наименование",
        "barcode": "Штрихкод",
    }

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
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
    formatting_fields = ["params"]
    FIELDS_MAPPINGS = {
        "length": "Длина в упаковке",
        "width": "Ширина в упаковке",
        "height": "Высота в упаковке",
    }

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        size_data = {}
        for element in value:
            param_name = element.get("name")
            for (
                size_field,
                size_field_mapping,
            ) in self.FIELDS_MAPPINGS.items():
                if size_field_mapping in param_name and element.get("unit") == "мм":
                    size_data[size_field] = self.convert_size_to_centimeters(
                        element.text
                    )
                    break

        return size_data

    def convert_size_to_centimeters(self, value: str) -> str:
        if value.isdigit():
            return str(int(value) / 10)
        return value


class CharacteristicsFormatter(Formatter):
    formatting_fields = ["params"]
    FORMATTED_CHARACTERISTICS_FIELD = "characteristics"
    EXCLUDE_CHARACTERISTICS_FIELDS = [
        "Ссылка на сертификат",
        "Id товара со старого сайта",
        "Сертификат соответствия",
        "Тип скидки",
        "Розничная цена",
    ]
    NAME_ATTR_FIELD = "name"

    def format(self, value: dict[str, Any] | Any | None = None) -> dict[str, Any]:
        return {
            self.FORMATTED_CHARACTERISTICS_FIELD: ";".join(
                f"{element.get(self.NAME_ATTR_FIELD)}|{element.text}"
                for element in value
                if element.get(self.NAME_ATTR_FIELD)
                not in self.EXCLUDE_CHARACTERISTICS_FIELDS
            )
        }
