import requests
from fake_useragent import UserAgent

from instrument.src import config

ua = UserAgent()


def get_xml(url: str = config.XML_URL) -> bytes:
    response = requests.get(url=url, headers={"User-Agent": ua.random})
    return response.content
