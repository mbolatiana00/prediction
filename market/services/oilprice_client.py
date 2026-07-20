import logging
from datetime import datetime, timezone

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

class OilPriceAPIError(Exception): 
    pass
class OilPriceClient : 
    def __init__(self):
        self.api_key = settings.OILPRICE_API_KEY
        self.base_url = settings.OILPRICE_BASE_URL

    def fetch_latest(self, by_code: str | None = None)->dict:

        headers = {"Authorization": f"Token {self.api_key}"}
        print("DEBUG api_key repr:", repr(self.api_key))
        print("DEBUG headers:", headers)
        print("DEBUG base_url:", self.base_url)
        params ={}
        if by_code:
            params["by_code"] = by_code
        try:
            response = requests.get(
                self.base_url, headers=headers, params=params, timeout=15
            )
            print("DEBUG request headers sent:", response.request.headers)
            print("DEBUG status code:", response.status_code)
            response.raise_for_status
        except requests.RequestException as exc:
            logger.error("Erreur lors de l'appel OilPriceAPI: %s", exc) 
            raise OilPriceAPIError(str(exc)) from exc
        return response.json()
    def parse_response(self, data:dict) ->dict:

        payload = data.get("data", {})
        if not payload: 
            raise OilPriceAPIError(f"Réponse inattendue de l'API: {data}")
        created_at_str =payload.get("created_at")
        fetched_at =(
            datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
            if created_at_str
            else datetime.now(timezone.utc)
        )
        return {
            "price": payload["price"],
            "currency": payload.get("currency", "USD"),
            "code": payload.get("code", "WTI_USD"),
            "fetched_at": fetched_at,
        }