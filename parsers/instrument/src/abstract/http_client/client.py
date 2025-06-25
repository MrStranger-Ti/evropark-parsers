import logging

import requests
from fake_useragent import UserAgent
from requests import Response

from src import config

log = logging.getLogger(__name__)


class HttpClient:
    ua = UserAgent()

    def get_response(self, url: str, **kwargs) -> Response:
        headers = {
            "User-Agent": self.ua.random,
        }
        headers.update(kwargs.get("headers", {}))
        try:
            response = requests.get(url, headers=headers, **kwargs)
            if response.status_code != 200:
                raise requests.exceptions.HTTPError(
                    f"Status code is not 200 ({response.status_code})"
                )

        except requests.exceptions.HTTPError as exc:
            msg = f"{str(exc)}. Maybe you set invalid API_KEY?"
            log.error(msg)
            raise exc.__class__(msg)

        except (requests.exceptions.Timeout, requests.exceptions.ReadTimeout) as exc:
            msg = f"{str(exc)}. No response from the server in {config.TIMEOUT} sec."
            log.error(msg)
            raise exc.__class__(msg)

        return response
