"""
Configuration Management System
===============================

Professional configuration management with environment-based settings,
validation, and secure defaults.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class AppConfig:
    """Application configuration settings."""
    name: str = "Climate Intelligence Platform"
    version: str = "3.0.0"
    environment: str = "development"
    debug: bool = False
    page_title: str = "Climate Intelligence Platform"
    page_icon: str = "🌍"
    layout: str = "wide"
    sidebar_state: str = "expanded"


@dataclass
class DataConfig:
    """Data processing configuration."""
    source_file: str = "../data/climate_events_prepared.csv"
    cache_enabled: bool = True
    cache_ttl: int = 3600  # 1 hour in seconds
    max_rows: Optional[int] = None
    date_format: str = "%Y-%m-%d"


@dataclass
class UIConfig:
    """User interface configuration."""
    theme: str = "light"
    show_sidebar: bool = True
    show_footer: bool = True
    default_chart_height: int = 400
    default_chart_width: int = 600
    animations_enabled: bool = True


@dataclass
class LoggingConfig:
    """Logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    log_to_file: bool = True
    log_file: str = "logs/app.log"
    max_file_size: int = 10485760  # 10MB
    backup_count: int = 5


@dataclass
class Settings:
    """Main settings container."""
    app: AppConfig = field(default_factory=AppConfig)
    data: DataConfig = field(default_factory=DataConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)


class ConfigManager:
    """
    Professional configuration manager with file loading,
    environment variable support, and validation.
    """

    def __init__(self, config_dir: Optional[Path] = None):
        self.config_dir = config_dir or Path(__file__).parent.parent.parent / "config"
        self.settings = Settings()
        self._load_configurations()

    def _load_configurations(self) -> None:
        """Load configurations from files and environment variables."""
        try:
            self._load_from_file()
            self._load_from_environment()
            self._validate_settings()
        except Exception as e:
            logger.error(f"Configuration loading failed: {e}")
            # Use defaults on error

    def _load_from_file(self) -> None:
        """Load configuration from YAML files."""
        config_files = {
            'app': 'app_config.yaml',
            'data': 'data_config.yaml',
            'ui': 'ui_config.yaml',
            'logging': 'logging_config.yaml'
        }

        for section, filename in config_files.items():
            config_path = self.config_dir / filename
            if config_path.exists():
                try:
                    with open(config_path, 'r', encoding='utf-8') as file:
                        config_data = yaml.safe_load(file) or {}
                        self._update_settings_section(section, config_data)
                except Exception as e:
                    logger.warning(f"Failed to load {filename}: {e}")

    def _load_from_environment(self) -> None:
        """Load configuration overrides from environment variables."""
        env_mappings = {
            'CLIMATE_APP_NAME': ('app', 'name'),
            'CLIMATE_DEBUG': ('app', 'debug'),
            'CLIMATE_DATA_SOURCE': ('data', 'source_file'),
            'CLIMATE_LOG_LEVEL': ('logging', 'level'),
        }

        for env_var, (section, key) in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                # Convert string values to appropriate types
                if key == 'debug':
                    value = value.lower() in ('true', '1', 'yes', 'on')
                self._set_nested_value(section, key, value)

    def _update_settings_section(self, section: str, data: Dict[str, Any]) -> None:
        """Update a settings section with new data."""
        section_obj = getattr(self.settings, section)
        for key, value in data.items():
            if hasattr(section_obj, key):
                setattr(section_obj, key, value)

    def _set_nested_value(self, section: str, key: str, value: Any) -> None:
        """Set a nested configuration value."""
        section_obj = getattr(self.settings, section)
        if hasattr(section_obj, key):
            setattr(section_obj, key, value)

    def _validate_settings(self) -> None:
        """Validate configuration settings."""
        # Validate logging level
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if self.settings.logging.level.upper() not in valid_log_levels:
            logger.warning(f"Invalid log level: {self.settings.logging.level}, using INFO")
            self.settings.logging.level = 'INFO'

        # Validate layout
        valid_layouts = ['centered', 'wide']
        if self.settings.app.layout not in valid_layouts:
            logger.warning(f"Invalid layout: {self.settings.app.layout}, using wide")
            self.settings.app.layout = 'wide'

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'app.name')."""
        try:
            parts = key.split('.')
            value = self.settings

            for part in parts:
                value = getattr(value, part)

            return value
        except AttributeError:
            return default

    def get_app_config(self) -> AppConfig:
        """Get application configuration."""
        return self.settings.app

    def get_data_config(self) -> DataConfig:
        """Get data configuration."""
        return self.settings.data

    def get_ui_config(self) -> UIConfig:
        """Get UI configuration."""
        return self.settings.ui

    def get_logging_config(self) -> LoggingConfig:
        """Get logging configuration."""
        return self.settings.logging

    def to_dict(self) -> Dict[str, Any]:
        """Export all settings as a dictionary."""
        return {
            'app': self.settings.app.__dict__,
            'data': self.settings.data.__dict__,
            'ui': self.settings.ui.__dict__,
            'logging': self.settings.logging.__dict__,
        }


# Global configuration instance
_config_manager: Optional[ConfigManager] = None


def get_config() -> ConfigManager:
    """Get the global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def init_config(config_dir: Optional[Path] = None) -> ConfigManager:
    """Initialize the global configuration manager."""
    global _config_manager
    _config_manager = ConfigManager(config_dir)
    return _config_manager