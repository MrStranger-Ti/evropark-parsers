from tqdm import tqdm

from src import config
from src.abstract.http_client.client import HttpClient
from src.objects.tqdm_config import GETTING_PRODUCT_CONFIG


def get_xml(url: str = config.XML_URL) -> bytes:
    with tqdm(**GETTING_PRODUCT_CONFIG):
        client = HttpClient()
        response = client.get_response(url=url)
        return response.content
