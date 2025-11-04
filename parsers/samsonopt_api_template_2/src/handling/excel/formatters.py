from typing import Any

from src.handling.manager import Formatter


class DefaultFieldsFormatter(Formatter):
    DEFAULT_FIELDS = [
        "number",
        "sku",
        "vendor_code",
        "manufacturer",
        "nds",
        "barcode",
    ]

    def format(self, data: dict[str, Any]) -> dict[str, Any]:
        return {
            field: value
            for field, value in data.items()
            if field in self.DEFAULT_FIELDS
        }


class NameFormatter(Formatter):
    NAME_FIELD = "name"

    def format(self, data: dict[str, Any]) -> dict[str, Any]:
        formatted_data = {}
        if name := data.get(self.NAME_FIELD):
            formatted_data[self.NAME_FIELD] = name[:200]

        return formatted_data


class DescriptionFormatter(Formatter):
    DESCRIPTION_FIELD = "description"

    def format(self, data: dict[str, Any]) -> dict[str, Any]:
        formatted_data = {}
        if description := data.get(self.DESCRIPTION_FIELD):
            formatted_data[self.DESCRIPTION_FIELD] = description[:2000]

        return formatted_data


class PriceFormatter(Formatter):
    PRICE_FIELD = "price_list"
    TYPES = ["infiltration"]
    FORMATTED_PRICE_FIELD = "price"

    def format(self, data: Any) -> dict[str, Any]:
        formatted_data = {}

        price_list = data.get(self.PRICE_FIELD)
        if price_list is None:
            return formatted_data

        for price_item in price_list:
            if price_item["type"] in self.TYPES:
                formatted_data.update({self.FORMATTED_PRICE_FIELD: price_item["value"]})
                break

        return formatted_data


class NDSFormatter(Formatter):
    NDS_FIELD = "nds"

    def format(self, data: dict[str, Any]) -> dict[str, Any]:
        return {self.NDS_FIELD: "без ндс"}


class ImagesFormatter(Formatter):
    IMAGES_FIELD = "photo_list"
    FORMATTED_IMAGES_FIELD = "image"
    MAX_FORMATTED_IMAGES = 5

    def format(self, data: Any) -> dict[str, Any]:
        formatted_data = {}

        images_list = data.get(self.IMAGES_FIELD)
        if images_list is None:
            return formatted_data

        for num, image in enumerate(images_list, start=1):
            if num <= self.MAX_FORMATTED_IMAGES:
                formatted_field = f"{self.FORMATTED_IMAGES_FIELD}_{num}"
                formatted_data[formatted_field] = image

        return formatted_data


class ListFieldFormatter(Formatter):
    LIST_FIELD = None
    FORMATTED_LIST_FIELDS = None

    def format(self, data: Any) -> dict[str, Any]:
        formatted_data = {}

        package_list = data.get(self.LIST_FIELD)
        if package_list is None:
            return formatted_data

        fields = {}
        for item in package_list:
            if (package_type := item.get("type")) in self.FORMATTED_LIST_FIELDS or []:
                fields.update({package_type: item.get("value")})

        formatted_data.update(fields)

        return formatted_data


class PackageFormatter(ListFieldFormatter):
    LIST_FIELD = "package_list"
    FORMATTED_LIST_FIELDS = [
        "unit",
    ]
