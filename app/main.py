# from fastapi import FastAPI
# from app.routes import churn, ltv, fraud, segmentation, engagement
# from app.utils.logger import setup_logger

# app = FastAPI(
#     title="AI-Powered CRM Backend",
#     description="FastAPI backend for CRM with ML predictions using Canada777 API",
#     version="1.0.0"
# )

# logger = setup_logger()

# app.include_router(churn.router, prefix="/churn", tags=["Churn Prediction"])
# app.include_router(ltv.router, prefix="/ltv", tags=["LTV Prediction"])
# app.include_router(fraud.router, prefix="/fraud", tags=["Fraud Detection"])
# app.include_router(segmentation.router, prefix="/segmentation", tags=["Segmentation"])
# app.include_router(engagement.router, prefix="/engagement", tags=["Engagement Prediction"])

# @app.get("/")
# async def root():
#     return {"message": "Welcome to the AI-Powered CRM Backend"}









# from fastapi import FastAPI, Depends
# from app.routes import churn, ltv, fraud, segmentation, engagement
# from app.utils.logger import setup_logger
# from app.utils.dependencies import get_website  # Import get_website from dependencies

# app = FastAPI(
#     title="AI-Powered CRM Backend",
#     description="FastAPI backend for CRM with ML predictions for multiple casino websites",
#     version="1.0.0"
# )

# logger = setup_logger()

# # Include routers with the website dependency
# app.include_router(
#     churn.router,
#     prefix="/churn",
#     tags=["Churn Prediction"],
#     dependencies=[Depends(get_website)]
# )
# app.include_router(
#     ltv.router,
#     prefix="/ltv",
#     tags=["LTV Prediction"],
#     dependencies=[Depends(get_website)]
# )
# app.include_router(
#     fraud.router,
#     prefix="/fraud",
#     tags=["Fraud Detection"],
#     dependencies=[Depends(get_website)]
# )
# app.include_router(
#     segmentation.router,
#     prefix="/segmentation",
#     tags=["Segmentation"],
#     dependencies=[Depends(get_website)]
# )
# app.include_router(
#     engagement.router,
#     prefix="/engagement",
#     tags=["Engagement Prediction"],
#     dependencies=[Depends(get_website)]
# )

# @app.get("/")
# async def root():
#     return {
#         "message": "Welcome to the AI-Powered CRM Backend",
#         "available_websites": ["canada777", "america777"]
#     }

# @app.get("/health")
# async def health_check():
#     return {"status": "healthy", "available_websites": ["canada777", "america777"]}




from fastapi import FastAPI, Depends
from app.routes import churn, ltv, fraud, segmentation, engagement
from app.utils.logger import setup_logger
from app.utils.dependencies import get_website

app = FastAPI(
    title="AI-Powered CRM Backend",
    description="FastAPI backend for CRM with ML predictions for multiple casino websites",
    version="1.0.0"
)

logger = setup_logger()

# Include routers with the website dependency
app.include_router(
    churn.router,
    prefix="/churn",
    tags=["Churn Prediction"],
    dependencies=[Depends(get_website)]
)
app.include_router(
    ltv.router,
    prefix="/ltv",
    tags=["LTV Prediction"],
    dependencies=[Depends(get_website)]
)
app.include_router(
    fraud.router,
    prefix="/fraud",
    tags=["Fraud Detection"],
    dependencies=[Depends(get_website)]
)
app.include_router(
    segmentation.router,
    prefix="/segmentation",
    tags=["Segmentation"],
    dependencies=[Depends(get_website)]
)
app.include_router(
    engagement.router,
    prefix="/engagement",
    tags=["Engagement Prediction"],
    dependencies=[Depends(get_website)]
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to the AI-Powered CRM Backend",
        "available_websites": ["canada777", "america777", "europa777"]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "available_websites": ["canada777", "america777", "europa777"]}