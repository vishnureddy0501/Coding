import json
import os
from dataclasses import dataclass

import boto3
from dotenv import load_dotenv


# Reads .env during local development.
# Existing environment variables are not overwritten.
load_dotenv()


SECRET_SETTING_NAMES = {
    "APP_NAME",
    "APP_ENV",
    "DEBUG",
    "WELCOME_MESSAGE",
    "DEMO_SECRET",
}


def load_aws_secret() -> None:
    """Load production settings from one AWS Secrets Manager JSON secret.

    Locally, APP_CONFIG_SECRET_ID is absent and .env remains the source of
    configuration. On EC2, boto3 receives temporary credentials from the
    attached EC2 IAM role; no AWS access key is stored in this application.
    """
    secret_id = os.getenv("APP_CONFIG_SECRET_ID")
    if not secret_id:
        return

    client = boto3.client("secretsmanager", region_name=os.getenv("AWS_REGION"))
    response = client.get_secret_value(SecretId=secret_id)
    secret_values = json.loads(response["SecretString"])

    if not isinstance(secret_values, dict):
        raise ValueError("AWS secret must be a JSON object")

    for name in SECRET_SETTING_NAMES:
        value = secret_values.get(name)
        if value is not None:
            os.environ[name] = str(value).lower() if isinstance(value, bool) else str(value)


def read_boolean(name: str, default: bool = False) -> bool:
    value = os.getenv(name, str(default))
    return value.lower() in {"true", "1", "yes"}


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_environment: str
    debug: bool
    welcome_message: str
    demo_secret: str


def get_settings() -> Settings:
    load_aws_secret()
    return Settings(
        app_name=os.getenv("APP_NAME", "FastAPI Docker Demo"),
        app_environment=os.getenv("APP_ENV", "development"),
        debug=read_boolean("DEBUG"),
        welcome_message=os.getenv("WELCOME_MESSAGE", "Hello from FastAPI"),
        demo_secret=os.getenv("DEMO_SECRET", "not-configured"),
    )


settings = get_settings()
