
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from app.services.data_service import DataService
from app.services.ml_service import MLService
from app.utils.dependencies import get_website
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/predict")
async def predict_fraud(website: str = Depends(get_website)):
    try:
        data_service = DataService(website)
        ml_service = MLService(website)

        raw_data = data_service.fetch_all_data()
        fraud_data, extra_metrics = data_service.preprocess_fraud_data(raw_data)

        if fraud_data.empty:
            logger.warning(f"No valid data for fraud prediction for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "fraud_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "fraud_rate": 0.0},
                    "trends": extra_metrics,
                    "recommendations": [],
                    "personalization_insights": [],
                    "metadata": {
                        "model_version": "v1.2",
                        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                        "data_freshness": "real-time"
                    }
                },
                "pagination": {
                    "page": 1,
                    "total_pages": 1,
                    "items_per_page": 0,
                    "total_items": 0
                },
                "errors": ["No valid data available for fraud prediction"],
                "localization": {
                    "currency": "USD",
                    "language": "en",
                    "region": "US"
                }
            }

        predictions = ml_service.predict_fraud(fraud_data)
        if not predictions:
            logger.warning(f"No fraud predictions generated for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "fraud_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "fraud_rate": 0.0},
                    "trends": extra_metrics,
                    "recommendations": [],
                    "personalization_insights": [],
                    "metadata": {
                        "model_version": "v1.2",
                        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                        "data_freshness": "real-time"
                    }
                },
                "pagination": {
                    "page": 1,
                    "total_pages": 1,
                    "items_per_page": 0,
                    "total_items": 0
                },
                "errors": ["No fraud predictions generated"],
                "localization": {
                    "currency": "USD",
                    "language": "en",
                    "region": "US"
                }
            }

        response = {
            "status": "success",
            "api_version": "1.0.0",
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
            "data": {
                "prediction_type": "fraud_prediction",
                "results": [
                    {
                        "user_id": pred["user_id"],
                        "fraud_prediction": pred["fraud_label"],
                        "confidence": pred["confidence"],
                        "metadata": {
                            "model_version": "v1.2",
                            "data_freshness": "real-time"
                        }
                    } for pred in predictions
                ],
                "metrics": {
                    "total_users": len(predictions),
                    "fraud_rate": float(sum(1 for p in predictions if p["fraud_label"] == "Fraud") / len(predictions)) if predictions else 0.0
                },
                "trends": extra_metrics,
                "recommendations": [
                    {
                        "type": "fraud_alert",
                        "message": f"Investigate user {p['user_id']} for potential fraud" if p["fraud_label"] == "Fraud" else f"Monitor user {p['user_id']}",
                        "priority": "high" if p["fraud_label"] == "Fraud" else "low"
                    } for p in predictions
                ],
                "personalization_insights": [
                    {
                        "user_id": p["user_id"],
                        "preferred_game": data_service.get_preferred_game(p["user_id"], raw_data),
                        "preferred_payment_method": data_service.get_preferred_payment_method(p["user_id"], raw_data)
                    } for p in predictions
                ],
                "metadata": {
                    "model_version": "v1.2",
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                    "data_freshness": "real-time"
                }
            },
            "pagination": {
                "page": 1,
                "total_pages": 10,
                "items_per_page": 100,
                "total_items": 1000
            },
            "errors": [],
            "localization": {
                "currency": "USD",
                "language": "en",
                "region": "US"
            }
        }

        return response

    except Exception as e:
        logger.error(f"Error in fraud prediction endpoint for {website}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
