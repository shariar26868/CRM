
import pandas as pd
import joblib
import os
import logging
from app.config.settings import settings

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MLService:
    def __init__(self, website: str):
        self.website = website
        self.model_dir = settings.WEBSITES[website].MODEL_DIR
        self.models = {}
        self.load_models()

    def load_models(self):
        model_files = ["churn_model.pkl", "ltv_model.pkl", "fraud_model.pkl", "segmentation_model.pkl", "engagement_model.pkl"]
        for model_file in model_files:
            model_path = os.path.join(self.model_dir, model_file)
            try:
                self.models[model_file] = joblib.load(model_path)
                logger.info(f"Loaded model from {model_path} for {self.website}")
            except Exception as e:
                logger.error(f"Error loading model {model_file} for {self.website}: {str(e)}")
                self.models[model_file] = None

    def predict_churn(self, data: pd.DataFrame):
        try:
            if data.empty or self.models["churn_model.pkl"] is None:
                logger.error(f"No data or model for churn prediction for {self.website}")
                return []
            X = data[["recency", "frequency", "monetary"]].fillna(0)
            model = self.models["churn_model.pkl"]
            predictions = model.predict(X)
            probabilities = model.predict_proba(X)[:, 1] if hasattr(model, "predict_proba") else [0.5] * len(predictions)
            results = [
                {
                    "user_id": user_id,
                    "churn_label": "Churn" if pred == 1 else "No Churn",
                    "churn_probability": float(prob),
                    "confidence": float(prob) if pred == 1 else float(1 - prob),
                    "retention_recommendation": "Offer free spins" if pred == 1 else "Maintain engagement"
                }
                for user_id, pred, prob in zip(data["user_id"], predictions, probabilities)
            ]
            logger.info(f"Predicted churn for {len(results)} users for {self.website}")
            return results
        except Exception as e:
            logger.error(f"Error predicting churn for {self.website}: {str(e)}")
            return []

    def predict_ltv(self, data: pd.DataFrame):
        try:
            if data.empty or self.models["ltv_model.pkl"] is None:
                logger.error(f"No data or model for LTV prediction for {self.website}")
                return []
            X = data[["total_deposits", "total_bonuses", "deposit_count"]].fillna(0)
            model = self.models["ltv_model.pkl"]
            predictions = model.predict(X)
            results = [
                {
                    "user_id": user_id,
                    "predicted_ltv": float(pred)
                }
                for user_id, pred in zip(data["user_id"], predictions)
            ]
            logger.info(f"Predicted LTV for {len(results)} users for {self.website}")
            return results
        except Exception as e:
            logger.error(f"Error predicting LTV for {self.website}: {str(e)}")
            return []

    def predict_fraud(self, data: pd.DataFrame):
        try:
            if data.empty or self.models["fraud_model.pkl"] is None:
                logger.error(f"No data or model for fraud prediction for {self.website}")
                return []
            X = data[["total_deposits", "total_wins", "rapid_deposits", "unique_ips"]].fillna(0)
            model = self.models["fraud_model.pkl"]
            predictions = model.predict(X)
            results = [
                {
                    "user_id": user_id,
                    "fraud_label": "Fraud" if pred == -1 else "No Fraud",
                    "confidence": 0.9 if pred == -1 else 0.1
                }
                for user_id, pred in zip(data["user_id"], predictions)
            ]
            logger.info(f"Predicted fraud for {len(results)} users for {self.website}")
            return results
        except Exception as e:
            logger.error(f"Error predicting fraud for {self.website}: {str(e)}")
            return []

    def predict_segmentation(self, data: pd.DataFrame):
        try:
            if data.empty or self.models["segmentation_model.pkl"] is None:
                logger.error(f"No data or model for segmentation prediction for {self.website}")
                return []
            X = data[["recency", "frequency", "monetary"]].fillna(0)
            model = self.models["segmentation_model.pkl"]
            predictions = model.predict(X)
            results = [
                {
                    "user_id": user_id,
                    "segment": int(pred)
                }
                for user_id, pred in zip(data["user_id"], predictions)
            ]
            logger.info(f"Predicted segmentation for {len(results)} users for {self.website}")
            return results
        except Exception as e:
            logger.error(f"Error predicting segmentation for {self.website}: {str(e)}")
            return []

    def predict_engagement(self, data: pd.DataFrame):
        try:
            if data.empty or self.models["engagement_model.pkl"] is None:
                logger.error(f"No data or model for engagement prediction for {self.website}")
                return []
            X = data[["activity_count", "recency", "deposit_count"]].fillna(0)
            model = self.models["engagement_model.pkl"]
            predictions = model.predict(X)
            probabilities = model.predict_proba(X)[:, 1] if hasattr(model, "predict_proba") else [0.5] * len(predictions)
            results = [
                {
                    "user_id": user_id,
                    "engagement_label": "Engaged" if pred == 1 else "Not Engaged",
                    "confidence": float(prob) if pred == 1 else float(1 - prob)
                }
                for user_id, pred, prob in zip(data["user_id"], predictions, probabilities)
            ]
            logger.info(f"Predicted engagement for {len(results)} users for {self.website}")
            return results
        except Exception as e:
            logger.error(f"Error predicting engagement for {self.website}: {str(e)}")
            return []
