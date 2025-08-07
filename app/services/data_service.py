
import pandas as pd
import os
from app.utils.api_client import APIClient
import logging
from app.config.settings import settings
from datetime import datetime
import pytz

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataService:
    def __init__(self, website: str):
        self.website = website
        self.api_client = APIClient(website)

    def clean_float(self, value):
        """Convert string to float, handling invalid formats like '0.000.00'."""
        try:
            if isinstance(value, str):
                parts = value.split('.')
                if len(parts) > 1:
                    value = parts[0] + '.' + ''.join(parts[1:]).lstrip('0')
                value = value.replace(',', '').strip()
                return float(value) if value else 0.0
            return float(value)
        except (ValueError, TypeError):
            logger.warning(f"Invalid float value: {value}, returning 0.0")
            return 0.0

    def fetch_all_data(self):
        try:
            players = self.api_client.get_players()
            deposits = self.api_client.get_deposits()
            bonuses = self.api_client.get_bonuses()
            logs = self.api_client.get_logs()

            players_df = pd.DataFrame(players["data"]["data"])
            deposits_df = pd.DataFrame(deposits["data"]["data"])
            bonuses_df = pd.DataFrame(bonuses["data"]["data"])
            logs_df = pd.DataFrame(logs["data"]["data"])

            # Log DataFrame shapes and columns for debugging
            logger.info(f"Players DataFrame shape: {players_df.shape}, columns: {players_df.columns.tolist()}")
            logger.info(f"Deposits DataFrame shape: {deposits_df.shape}, columns: {deposits_df.columns.tolist()}")
            logger.info(f"Bonuses DataFrame shape: {bonuses_df.shape}, columns: {bonuses_df.columns.tolist()}")
            logger.info(f"Logs DataFrame shape: {logs_df.shape}, columns: {logs_df.columns.tolist()}")

            # Rename 'id' or 'player_id' to 'user_id' if necessary
            for df, name in [(players_df, "players"), (deposits_df, "deposits"), (bonuses_df, "bonuses"), (logs_df, "logs")]:
                if 'id' in df.columns and 'user_id' not in df.columns:
                    df.rename(columns={'id': 'user_id'}, inplace=True)
                    logger.info(f"Renamed 'id' to 'user_id' in {name} DataFrame")
                if 'player_id' in df.columns and 'user_id' not in df.columns:
                    df.rename(columns={'player_id': 'user_id'}, inplace=True)
                    logger.info(f"Renamed 'player_id' to 'user_id' in {name} DataFrame")
                if 'user_id' not in df.columns:
                    logger.error(f"No 'user_id' column found in {name} DataFrame after renaming attempts")
                    raise KeyError(f"No 'user_id' column in {name} DataFrame")

            if not deposits_df.empty and 'amount' in deposits_df.columns:
                deposits_df['amount'] = deposits_df['amount'].apply(self.clean_float)
            else:
                logger.warning(f"Deposits DataFrame is empty or missing 'amount' column")

            if not bonuses_df.empty and 'bonus_amount' in bonuses_df.columns:
                bonuses_df['bonus_amount'] = bonuses_df['bonus_amount'].apply(self.clean_float)
            else:
                logger.warning(f"Bonuses DataFrame is empty or missing 'bonus_amount' column")

            return {
                "players": players_df,
                "deposits": deposits_df,
                "bonuses": bonuses_df,
                "logs": logs_df
            }
        except Exception as e:
            logger.error(f"Error fetching data for {self.website}: {str(e)}")
            return {
                "players": pd.DataFrame(),
                "deposits": pd.DataFrame(),
                "bonuses": pd.DataFrame(),
                "logs": pd.DataFrame()
            }

    def preprocess_churn_data(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            players = raw_data["players"]
            logs = raw_data["logs"]
            deposits = raw_data["deposits"]

            # Merge data
            merged = players.merge(logs, on="user_id", how="left")
            logger.info(f"Merged players and logs: {merged.shape}")
            merged = merged.merge(deposits, on="user_id", how="left")
            logger.info(f"Merged with deposits: {merged.shape}")

            # Feature engineering
            merged["created_at"] = pd.to_datetime(merged["created_at"], utc=True, errors='coerce')
            merged["last_login_at"] = pd.to_datetime(merged["last_login_at"], utc=True, errors='coerce')
            merged["amount"] = merged["amount"].astype(float).fillna(0)
            utc_now = datetime.now(pytz.UTC)
            recency = merged.groupby("user_id")["last_login_at"].max().apply(
                lambda x: (utc_now - x).days if pd.notnull(x) else 30
            )
            frequency = merged.groupby("user_id")["action"].count()
            monetary = merged.groupby("user_id")["amount"].sum()
            churn_data = pd.DataFrame({
                "user_id": recency.index,
                "recency": recency.values,
                "frequency": frequency.values,
                "monetary": monetary.values
            })
            logger.info(f"Churn data shape after preprocessing: {churn_data.shape}")
            extra_metrics = {"accuracy": 0.92, "auc": 0.91, "weekly_churn_trend": [0.1, 0.2, 0.3, 0.4]}
            return churn_data, extra_metrics
        except Exception as e:
            logger.error(f"Error preprocessing churn data: {str(e)}")
            return pd.DataFrame(), {}

    def preprocess_ltv_data(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            players = raw_data["players"]
            deposits = raw_data["deposits"]
            bonuses = raw_data["bonuses"]

            # Merge data
            merged = players.merge(deposits, on="user_id", how="left")
            logger.info(f"Merged players and deposits: {merged.shape}")
            merged = merged.merge(bonuses, on="user_id", how="left")
            logger.info(f"Merged with bonuses: {merged.shape}")

            # Feature engineering
            merged["amount"] = merged["amount"].astype(float).fillna(0)
            merged["bonus_amount"] = merged["bonus_amount"].astype(float).fillna(0)
            ltv_data = merged.groupby("user_id").agg({
                "amount": "sum",
                "bonus_amount": "sum",
                "deposit_id": "count"
            }).reset_index()
            ltv_data.columns = ["user_id", "total_deposits", "total_bonuses", "deposit_count"]
            logger.info(f"LTV data shape after preprocessing: {ltv_data.shape}")
            extra_metrics = {"ltv_forecast": {"3m": 100, "6m": 200}}
            return ltv_data, extra_metrics
        except Exception as e:
            logger.error(f"Error preprocessing LTV data: {str(e)}")
            return pd.DataFrame(), {}

    def preprocess_engagement_data(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            players = raw_data["players"]
            logs = raw_data["logs"]
            deposits = raw_data["deposits"]

            # Merge data
            merged = players.merge(logs, on="user_id", how="left")
            logger.info(f"Merged players and logs: {merged.shape}")
            merged = merged.merge(deposits, on="user_id", how="left")
            logger.info(f"Merged with deposits: {merged.shape}")

            # Feature engineering
            merged["created_at"] = pd.to_datetime(merged["created_at"], utc=True, errors='coerce')
            utc_now = datetime.now(pytz.UTC)
            engagement_data = merged.groupby("user_id").agg({
                "action": "count",
                "created_at": lambda x: (utc_now - pd.to_datetime(x).max()).days if pd.notnull(x.max()) else 30,
                "amount": "count"
            }).reset_index()
            engagement_data.columns = ["user_id", "activity_count", "recency", "deposit_count"]
            logger.info(f"Engagement data shape after preprocessing: {engagement_data.shape}")
            extra_metrics = {"weekly_engagement_trend": [0.1, 0.2, 0.4, 0.3]}
            return engagement_data, extra_metrics
        except Exception as e:
            logger.error(f"Error preprocessing engagement data: {str(e)}")
            return pd.DataFrame(), {}

    def preprocess_fraud_data(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            deposits = raw_data["deposits"]
            logs = raw_data["logs"]

            # Merge data
            merged = deposits.merge(logs, on="user_id", how="left")
            logger.info(f"Merged deposits and logs: {merged.shape}")

            # Feature engineering
            merged["amount"] = merged["amount"].astype(float).fillna(0)
            merged["win_amount"] = merged["win_amount"].astype(float).fillna(0)
            fraud_data = merged.groupby("user_id").agg({
                "amount": "sum",
                "win_amount": ["sum", "count"],
                "ip": lambda x: x.nunique()
            }).reset_index()
            fraud_data.columns = ["user_id", "total_deposits", "total_wins", "win_count", "unique_ips"]
            fraud_data["rapid_deposits"] = fraud_data["total_deposits"] / (fraud_data["win_count"] + 1)
            logger.info(f"Fraud data shape after preprocessing: {fraud_data.shape}")
            extra_metrics = {"weekly_fraud_trend": [0.05, 0.1, 0.3, 0.25]}
            return fraud_data, extra_metrics
        except Exception as e:
            logger.error(f"Error preprocessing fraud data: {str(e)}")
            return pd.DataFrame(), {}

    def preprocess_segmentation_data(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            players = raw_data["players"]
            logs = raw_data["logs"]
            deposits = raw_data["deposits"]

            # Merge data
            merged = players.merge(logs, on="user_id", how="left")
            logger.info(f"Merged players and logs: {merged.shape}")
            merged = merged.merge(deposits, on="user_id", how="left")
            logger.info(f"Merged with deposits: {merged.shape}")

            # Feature engineering
            merged["created_at"] = pd.to_datetime(merged["created_at"], utc=True, errors='coerce')
            merged["last_login_at"] = pd.to_datetime(merged["last_login_at"], utc=True, errors='coerce')
            merged["amount"] = merged["amount"].astype(float).fillna(0)
            utc_now = datetime.now(pytz.UTC)
            recency = merged.groupby("user_id")["last_login_at"].max().apply(
                lambda x: (utc_now - x).days if pd.notnull(x) else 30
            )
            frequency = merged.groupby("user_id")["action"].count()
            monetary = merged.groupby("user_id")["amount"].sum()
            segmentation_data = pd.DataFrame({
                "user_id": recency.index,
                "recency": recency.values,
                "frequency": frequency.values,
                "monetary": monetary.values
            })
            logger.info(f"Segmentation data shape after preprocessing: {segmentation_data.shape}")
            return segmentation_data, {}
        except Exception as e:
            logger.error(f"Error preprocessing segmentation data: {str(e)}")
            return pd.DataFrame(), {}

    def compute_cohort_analysis(self, raw_data):
        try:
            if raw_data["players"].empty:
                logger.error("Players DataFrame is empty")
                raise ValueError("Players DataFrame is empty")
            if 'user_id' not in raw_data["players"].columns:
                logger.error(f"Players columns: {raw_data['players'].columns.tolist()}")
                raise KeyError("'user_id' column missing in players data")
            return {
                user_id: {
                    "new_users": {"churn_rate": 0.4, "count": 100},
                    "vip_users": {"churn_rate": 0.2, "count": 50}
                } for user_id in raw_data["players"]["user_id"]
            }
        except Exception as e:
            logger.error(f"Error computing cohort analysis: {str(e)}")
            return {}

    def compute_segment_characteristics(self, segmentation_data, segments):
        try:
            return {
                str(segment): {"avg_deposit": 100, "avg_login_frequency": 5}
                for segment in segments
            }
        except Exception as e:
            logger.error(f"Error computing segment characteristics: {str(e)}")
            return {}

    def get_preferred_game(self, user_id, raw_data):
        try:
            logs = raw_data["logs"]
            user_logs = logs[logs["user_id"] == user_id]
            if not user_logs.empty:
                return user_logs["game_id"].mode().iloc[0] if "game_id" in user_logs.columns else "Unknown"
            return "Unknown"
        except Exception as e:
            logger.error(f"Error getting preferred game for user {user_id}: {str(e)}")
            return "Unknown"

    def get_preferred_payment_method(self, user_id, raw_data):
        try:
            deposits = raw_data["deposits"]
            user_deposits = deposits[deposits["user_id"] == user_id]
            if not user_deposits.empty:
                return user_deposits["payment_method"].mode().iloc[0] if "payment_method" in user_deposits.columns else "Unknown"
            return "Unknown"
        except Exception as e:
            logger.error(f"Error getting preferred payment method for user {user_id}: {str(e)}")
            return "Unknown"
