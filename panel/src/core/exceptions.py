"""
Application Exceptions
=====================

Custom exception classes for the Climate Intelligence Platform.
"""


class ClimateIntelligenceError(Exception):
    """Base exception for the Climate Intelligence Platform."""

    def __init__(self, message: str, error_code: str = "GENERIC_ERROR"):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class DataLoadError(ClimateIntelligenceError):
    """Raised when data loading fails."""

    def __init__(self, message: str = "Failed to load data"):
        super().__init__(message, "DATA_LOAD_ERROR")


class DataValidationError(ClimateIntelligenceError):
    """Raised when data validation fails."""

    def __init__(self, message: str = "Data validation failed"):
        super().__init__(message, "DATA_VALIDATION_ERROR")


class ConfigurationError(ClimateIntelligenceError):
    """Raised when configuration is invalid."""

    def __init__(self, message: str = "Configuration error"):
        super().__init__(message, "CONFIGURATION_ERROR")


class AnalyticsError(ClimateIntelligenceError):
    """Raised when analytics computation fails."""

    def __init__(self, message: str = "Analytics computation failed"):
        super().__init__(message, "ANALYTICS_ERROR")


class VisualizationError(ClimateIntelligenceError):
    """Raised when visualization creation fails."""

    def __init__(self, message: str = "Visualization creation failed"):
        super().__init__(message, "VISUALIZATION_ERROR")