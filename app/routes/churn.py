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
async def predict_churn(website: str = Depends(get_website)):
    try:
        data_service = DataService(website)
        ml_service = MLService(website)

        raw_data = data_service.fetch_all_data()
        churn_data, extra_metrics = data_service.preprocess_churn_data(raw_data)

        if churn_data.empty:
            logger.warning(f"No valid data for churn prediction for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "churn_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "churn_rate": 0.0},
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
                "errors": ["No valid data available for churn prediction"],
                "localization": {
                    "currency": "USD",
                    "language": "en",
                    "region": "US"
                }
            }

        predictions = ml_service.predict_churn(churn_data)
        if not predictions:
            logger.warning(f"No churn predictions generated for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "churn_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "churn_rate": 0.0},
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
                "errors": ["No churn predictions generated"],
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
                "prediction_type": "churn_prediction",
                "results": [
                    {
                        "user_id": pred["user_id"],
                        "churn_prediction": pred["churn_label"],
                        "churn_probability": pred["churn_probability"],
                        "confidence": pred["confidence"],
                        "metadata": {
                            "model_version": "v1.2",
                            "data_freshness": "real-time"
                        }
                    } for pred in predictions
                ],
                "metrics": {
                    "total_users": len(predictions),
                    "churn_rate": float(sum(1 for p in predictions if p["churn_label"] == "Churn") / len(predictions)) if predictions else 0.0
                },
                "trends": extra_metrics,
                "recommendations": [
                    {
                        "type": "retention_offer",
                        "message": pred["retention_recommendation"],
                        "priority": "high" if pred["churn_probability"] > 0.7 else "medium"
                    } for pred in predictions
                ],
                "personalization_insights": [
                    {
                        "user_id": pred["user_id"],
                        "preferred_game": data_service.get_preferred_game(pred["user_id"], raw_data),
                        "preferred_payment_method": data_service.get_preferred_payment_method(pred["user_id"], raw_data)
                    } for pred in predictions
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
        logger.error(f"Error in churn prediction endpoint for {website}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))