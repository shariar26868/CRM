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
async def predict_ltv(website: str = Depends(get_website)):
    try:
        data_service = DataService(website)
        ml_service = MLService(website)

        raw_data = data_service.fetch_all_data()
        ltv_data, extra_metrics = data_service.preprocess_ltv_data(raw_data)

        if ltv_data.empty:
            logger.warning(f"No valid data for LTV prediction for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "ltv_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "average_ltv": 0.0},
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
                "errors": ["No valid data available for LTV prediction"],
                "localization": {
                    "currency": "USD",
                    "language": "en",
                    "region": "US"
                }
            }

        predictions = ml_service.predict_ltv(ltv_data)
        if not predictions:
            logger.warning(f"No LTV predictions generated for {website}")
            return {
                "status": "error",
                "api_version": "1.0.0",
                "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S+06"),
                "data": {
                    "prediction_type": "ltv_prediction",
                    "results": [],
                    "metrics": {"total_users": 0, "average_ltv": 0.0},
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
                "errors": ["No LTV predictions generated"],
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
                "prediction_type": "ltv_prediction",
                "results": [
                    {
                        "user_id": pred["user_id"],
                        "predicted_ltv": pred["predicted_ltv"],
                        "metadata": {
                            "model_version": "v1.2",
                            "data_freshness": "real-time"
                        }
                    } for pred in predictions
                ],
                "metrics": {
                    "total_users": len(predictions),
                    "average_ltv": float(sum(p["predicted_ltv"] for p in predictions) / len(predictions)) if predictions else 0.0
                },
                "trends": extra_metrics,
                "recommendations": [
                    {
                        "type": "bonus_offer",
                        "message": f"Offer bonus to user {p['user_id']} with predicted LTV {p['predicted_ltv']:.2f}",
                        "priority": "high" if p["predicted_ltv"] > 1000 else "medium"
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
        logger.error(f"Error in LTV prediction endpoint for {website}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))