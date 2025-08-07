
import requests
from datetime import datetime, timedelta
from pathlib import Path
from app.config.settings import settings
import logging
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class APIClient:
    def __init__(self, website: str):
        if website not in settings.WEBSITES:
            raise ValueError(f"Website {website} not configured")
        self.website = website
        self.config = settings.WEBSITES[website]
        self.base_url = self.config.API_URL
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": self.config.API_AUTH
        }
        self.session = requests.Session()
        retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        self.session.mount("https://", HTTPAdapter(max_retries=retries))
        self.data_dir = self.config.DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def clear_data_dir(self):
        try:
            for file in self.data_dir.glob("*.json"):
                file.unlink()
            logger.info(f"Cleared existing JSON files in data directory for {self.website}")
        except Exception as e:
            logger.error(f"Error clearing data directory for {self.website}: {str(e)}")

    def save_data(self, endpoint, data):
        try:
            file_path = self.data_dir / f"{endpoint}.json"
            with open(file_path, "w") as f:
                json.dump(data, f, indent=2)
            logger.info(f"Saved data to {file_path} for {self.website}")
        except Exception as e:
            logger.error(f"Error saving data for {endpoint} in {self.website}: {str(e)}")

    def fetch_data(self, endpoint: str, created_at: str = None):
        try:
            endpoint_mapping = {
                "players": "players_details",
                "deposits": "players_deposit_details",
                "bonuses": "players_bonus_details",
                "logs": "players_log_details"
            }
            api_endpoint = endpoint_mapping.get(endpoint, endpoint)
            url = f"{self.base_url}/{api_endpoint}"
            params = {"createdAt": created_at} if created_at else {}
            response = self.session.get(url, headers=self.headers, params=params, timeout=120)
            response.raise_for_status()
            data = response.json()
            if data.get("success"):
                return data
            else:
                logger.error(f"Failed to fetch data from {api_endpoint} for {created_at} in {self.website}: {data.get('message')}")
                raise Exception(f"API returned failure: {data.get('message')}")
        except Exception as e:
            logger.error(f"Error fetching data from {api_endpoint} for {created_at} in {self.website}: {str(e)}")
            # Fallback to local JSON file if available
            file_path = self.data_dir / f"{endpoint}.json"
            if file_path.exists():
                logger.info(f"Loading data from {file_path} for {self.website}")
                with open(file_path, "r") as f:
                    return json.load(f)
            raise Exception(f"Failed to fetch data from {api_endpoint}: {str(e)}")

    def get_players(self):
        return self.fetch_data("players")

    def get_deposits(self):
        return self.fetch_data("deposits")

    def get_bonuses(self):
        return self.fetch_data("bonuses")

    def get_logs(self):
        return self.fetch_data("logs")

    def get_last_7_days_data(self, endpoint: str):
        data = []
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            logger.info(f"Fetching data for {endpoint} on {date} in {self.website}")
            daily_data = self.fetch_data(endpoint, created_at=date)
            logger.info(f"Fetched {len(daily_data['data']['data'])} records for {endpoint} on {date} in {self.website}")
            data.extend(daily_data["data"]["data"])
        logger.info(f"Total fetched {len(data)} records for {endpoint} over last 7 days in {self.website}")
        if data:
            self.save_data(endpoint, {"success": True, "message": f"{endpoint} fetched successfully", "data": {"data": data}})
        return {"data": {"data": data}}
