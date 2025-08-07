


# from pydantic import BaseModel, Field
# from pathlib import Path

# class WebsiteConfig(BaseModel):
#     API_URL: str = Field(..., env="API_URL")
#     API_AUTH: str = Field(..., env="API_AUTH")
#     DATA_DIR: Path = Field(..., env="DATA_DIR")
#     MODEL_DIR: Path = Field(..., env="MODEL_DIR")

# class Settings(BaseModel):
#     WEBSITES: dict = {
#         "canada777": WebsiteConfig(
#             API_URL="https://canada777.com/api",
#             API_AUTH="Basic canada777",
#             DATA_DIR=Path("data/canada777"),
#             MODEL_DIR=Path("data/canada777/models")
#         ),
#         "america777": WebsiteConfig(
#             API_URL="https://america777.com/api",
#             API_AUTH="Basic america777",
#             DATA_DIR=Path("data/america777"),
#             MODEL_DIR=Path("data/america777/models")
#         ),
#         "europa777": WebsiteConfig(
#             API_URL="https://backoffice.europa777.com/api",
#             API_AUTH="Basic europa777",
#             DATA_DIR=Path("data/europa777"),
#             MODEL_DIR=Path("data/europa777/models")
#         )
#     }

#     model_config = {
#         "env_file": ".env",
#         "env_file_encoding": "utf-8"
#     }

# settings = Settings()





# from pydantic import BaseModel, Field
# from pathlib import Path

# class WebsiteConfig(BaseModel):
#     API_URL: str = Field(..., env="API_URL")
#     API_AUTH: str = Field(..., env="API_AUTH")
#     DATA_DIR: Path = Field(..., env="DATA_DIR")
#     MODEL_DIR: Path = Field(..., env="MODEL_DIR")

# class Settings(BaseModel):
#     WEBSITES: dict = {
#         "canada777": WebsiteConfig(
#             API_URL="https://canada777.com/api",
#             API_AUTH="Basic canada777",
#             DATA_DIR=Path("data/canada777"),
#             MODEL_DIR=Path("data/canada777/models")
#         ),
#         "america777": WebsiteConfig(
#             API_URL="https://america777.com/api",
#             API_AUTH="Basic america777",
#             DATA_DIR=Path("data/america777"),
#             MODEL_DIR=Path("data/america777/models")
#         ),
#         "europa777": WebsiteConfig(
#             API_URL="https://backoffice.europa777.com/api",
#             API_AUTH="Basic europa777",
#             DATA_DIR=Path("data/europa777"),
#             MODEL_DIR=Path("data/europa777/models")
#         )
#     }

#     model_config = {
#         "env_file": ".env",
#         "env_file_encoding": "utf-8"
#     }

# settings = Settings()





from pydantic import BaseModel, Field
from pathlib import Path

class WebsiteConfig(BaseModel):
    API_URL: str = Field(..., env="API_URL")
    API_AUTH: str = Field(..., env="API_AUTH")
    DATA_DIR: Path = Field(..., env="DATA_DIR")
    MODEL_DIR: Path = Field(..., env="MODEL_DIR")

class Settings(BaseModel):
    WEBSITES: dict = {
        "canada777": WebsiteConfig(
            API_URL="https://canada777.com/api",
            API_AUTH="Basic canada777",
            DATA_DIR=Path("data/canada777"),
            MODEL_DIR=Path("data/canada777/models")
        ),
        "america777": WebsiteConfig(
            API_URL="https://america777.com/api",
            API_AUTH="Basic america777",
            DATA_DIR=Path("data/america777"),
            MODEL_DIR=Path("data/america777/models")
        ),
        "europa777": WebsiteConfig(
            API_URL="https://backoffice.europa777.com/api",
            API_AUTH="Basic europa777",
            DATA_DIR=Path("data/europa777"),
            MODEL_DIR=Path("data/europa777/models")
        ),
        "brasil777": WebsiteConfig(
            API_URL="https://backoffice.brasil777.com/api",
            API_AUTH="Basic brasil777",
            DATA_DIR=Path("data/brasil777"),
            MODEL_DIR=Path("data/brasil777/models")
        )
    }

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }

settings = Settings()

