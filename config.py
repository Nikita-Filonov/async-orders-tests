from pydantic import PositiveFloat
from pydantic_settings import BaseSettings, SettingsConfigDict


class TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    orders_base_url: str = "http://127.0.0.1:8011"
    warehouse_base_url: str = "http://127.0.0.1:8012"
    kafka_bootstrap_servers: str = "127.0.0.1:19092"
    warehouse_group_id: str = "warehouse"
    request_timeout_seconds: PositiveFloat = 5
    wait_timeout_seconds: PositiveFloat = 10
    poll_interval_seconds: PositiveFloat = 0.1


settings = TestSettings()
