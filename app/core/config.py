
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Scrappa API configuration
    scrappa_api_key: SecretStr | None = None
    scrappa_base_url: str = "https://scrappa.co/api/"

    # Data freshness configuration
    max_data_age_days: int = 30

    # HTTP request configuration
    request_timeout: int = 30

    # External property provider configuration
    external_properties_99acres_enabled: bool = False
    external_properties_magicbricks_enabled: bool = False
    external_properties_nobroker_enabled: bool = False
    external_properties_housing_enabled: bool = False
    external_properties_youtube_enabled: bool = True
    external_properties_instagram_enabled: bool = True
    external_properties_facebook_enabled: bool = True
    external_properties_telegram_enabled: bool = True

    # Application configuration
    app_name: str = "Property Aggregator"
    environment: str = "development"
    firecrawl_api_key: SecretStr | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Create settings instance
settings = Settings()
