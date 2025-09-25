"""
Utility Functions and Helpers
=============================

Common utility functions used throughout the Climate Intelligence Platform.
"""

import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


def format_number(value: Union[int, float], precision: int = 2) -> str:
    """
    Format numbers for display with appropriate units.

    Args:
        value: Number to format
        precision: Decimal places for formatting

    Returns:
        Formatted string representation
    """
    try:
        if pd.isna(value) or value is None:
            return "N/A"

        if abs(value) >= 1e9:
            return f"{value/1e9:.{precision}f}B"
        elif abs(value) >= 1e6:
            return f"{value/1e6:.{precision}f}M"
        elif abs(value) >= 1e3:
            return f"{value/1e3:.{precision}f}K"
        else:
            return f"{value:.{precision}f}"
    except (TypeError, ValueError):
        return str(value)


def format_percentage(value: Union[int, float], precision: int = 1) -> str:
    """
    Format decimal as percentage.

    Args:
        value: Decimal value (0-1)
        precision: Decimal places

    Returns:
        Formatted percentage string
    """
    try:
        if pd.isna(value) or value is None:
            return "N/A"
        return f"{value * 100:.{precision}f}%"
    except (TypeError, ValueError):
        return str(value)


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, handling division by zero.

    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value for division by zero

    Returns:
        Division result or default value
    """
    try:
        if denominator == 0 or pd.isna(denominator):
            return default
        return numerator / denominator
    except (TypeError, ValueError):
        return default


def clean_column_name(name: str) -> str:
    """
    Clean column name for display.

    Args:
        name: Raw column name

    Returns:
        Cleaned column name
    """
    return name.replace('_', ' ').title()


def calculate_risk_level(risk_score: float) -> str:
    """
    Determine risk level based on risk score.

    Args:
        risk_score: Risk score (0-1)

    Returns:
        Risk level string
    """
    if pd.isna(risk_score) or risk_score < 0:
        return "Unknown"
    elif risk_score < 0.25:
        return "Low"
    elif risk_score < 0.5:
        return "Moderate"
    elif risk_score < 0.75:
        return "High"
    else:
        return "Extreme"


def get_risk_color(risk_level: str) -> str:
    """
    Get color for risk level visualization.

    Args:
        risk_level: Risk level string

    Returns:
        Color code
    """
    color_map = {
        "Low": "#27ae60",      # Green
        "Moderate": "#f39c12", # Orange
        "High": "#e67e22",     # Dark orange
        "Extreme": "#e74c3c",  # Red
        "Unknown": "#95a5a6"   # Gray
    }
    return color_map.get(risk_level, "#95a5a6")


def validate_data_frame(df: pd.DataFrame, required_columns: List[str] = None) -> Dict[str, Any]:
    """
    Validate DataFrame quality and completeness.

    Args:
        df: DataFrame to validate
        required_columns: List of required columns

    Returns:
        Validation results dictionary
    """
    if df is None or df.empty:
        return {
            "is_valid": False,
            "error": "DataFrame is empty or None",
            "missing_columns": required_columns or [],
            "completeness": 0.0
        }

    results = {"is_valid": True, "error": None}

    # Check required columns
    if required_columns:
        missing_columns = [col for col in required_columns if col not in df.columns]
        results["missing_columns"] = missing_columns
        if missing_columns:
            results["is_valid"] = False
            results["error"] = f"Missing required columns: {missing_columns}"

    # Calculate completeness
    total_cells = len(df) * len(df.columns)
    missing_cells = df.isnull().sum().sum()
    results["completeness"] = (total_cells - missing_cells) / total_cells if total_cells > 0 else 0

    # Additional quality checks
    results["row_count"] = len(df)
    results["column_count"] = len(df.columns)
    results["duplicate_rows"] = df.duplicated().sum()
    results["memory_usage_mb"] = df.memory_usage(deep=True).sum() / 1024 / 1024

    return results


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate text to specified length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix for truncated text

    Returns:
        Truncated text
    """
    if not isinstance(text, str) or len(text) <= max_length:
        return str(text)
    return text[:max_length - len(suffix)] + suffix


def group_small_categories(df: pd.DataFrame, column: str, min_count: int = 5,
                          other_label: str = "Other") -> pd.DataFrame:
    """
    Group small categories into "Other" category.

    Args:
        df: DataFrame
        column: Column to process
        min_count: Minimum count to keep category separate
        other_label: Label for grouped categories

    Returns:
        DataFrame with grouped categories
    """
    if column not in df.columns:
        return df

    df_copy = df.copy()
    value_counts = df_copy[column].value_counts()
    small_categories = value_counts[value_counts < min_count].index

    df_copy[column] = df_copy[column].replace(small_categories, other_label)
    return df_copy


def create_date_features(df: pd.DataFrame, date_column: str) -> pd.DataFrame:
    """
    Create additional date-based features from a date column.

    Args:
        df: DataFrame
        date_column: Name of date column

    Returns:
        DataFrame with additional date features
    """
    if date_column not in df.columns:
        return df

    df_copy = df.copy()

    try:
        # Ensure datetime type
        df_copy[date_column] = pd.to_datetime(df_copy[date_column], errors='coerce')

        # Extract features
        df_copy[f'{date_column}_year'] = df_copy[date_column].dt.year
        df_copy[f'{date_column}_month'] = df_copy[date_column].dt.month
        df_copy[f'{date_column}_quarter'] = df_copy[date_column].dt.quarter
        df_copy[f'{date_column}_day_of_week'] = df_copy[date_column].dt.dayofweek
        df_copy[f'{date_column}_day_of_year'] = df_copy[date_column].dt.dayofyear

        # Season mapping
        season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                     3: 'Spring', 4: 'Spring', 5: 'Spring',
                     6: 'Summer', 7: 'Summer', 8: 'Summer',
                     9: 'Fall', 10: 'Fall', 11: 'Fall'}
        df_copy[f'{date_column}_season'] = df_copy[f'{date_column}_month'].map(season_map)

    except Exception as e:
        logger.warning(f"Failed to create date features: {e}")

    return df_copy


def calculate_moving_average(series: pd.Series, window: int = 7) -> pd.Series:
    """
    Calculate moving average of a series.

    Args:
        series: Input series
        window: Window size for moving average

    Returns:
        Series with moving average
    """
    try:
        return series.rolling(window=window, min_periods=1).mean()
    except Exception as e:
        logger.warning(f"Failed to calculate moving average: {e}")
        return series


def detect_outliers(series: pd.Series, method: str = "iqr",
                   multiplier: float = 1.5) -> pd.Series:
    """
    Detect outliers in a numeric series.

    Args:
        series: Numeric series
        method: Method to use ('iqr' or 'zscore')
        multiplier: Multiplier for outlier detection

    Returns:
        Boolean series indicating outliers
    """
    try:
        if method == "iqr":
            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - multiplier * IQR
            upper_bound = Q3 + multiplier * IQR
            return (series < lower_bound) | (series > upper_bound)

        elif method == "zscore":
            from scipy import stats
            z_scores = np.abs(stats.zscore(series.dropna()))
            return pd.Series(z_scores > multiplier, index=series.index)

    except Exception as e:
        logger.warning(f"Failed to detect outliers: {e}")

    return pd.Series(False, index=series.index)


def standardize_country_names(df: pd.DataFrame, country_column: str) -> pd.DataFrame:
    """
    Standardize country names for consistency.

    Args:
        df: DataFrame
        country_column: Name of country column

    Returns:
        DataFrame with standardized country names
    """
    if country_column not in df.columns:
        return df

    df_copy = df.copy()

    # Common country name mappings
    country_mapping = {
        'USA': 'United States',
        'US': 'United States',
        'United States of America': 'United States',
        'UK': 'United Kingdom',
        'Britain': 'United Kingdom',
        'Great Britain': 'United Kingdom',
    }

    # Apply mappings
    df_copy[country_column] = df_copy[country_column].replace(country_mapping)

    # Clean whitespace and capitalize
    df_copy[country_column] = df_copy[country_column].str.strip().str.title()

    return df_copy


def create_summary_statistics(df: pd.DataFrame, group_by: str = None) -> Dict[str, Any]:
    """
    Create comprehensive summary statistics.

    Args:
        df: DataFrame
        group_by: Optional column to group by

    Returns:
        Summary statistics dictionary
    """
    try:
        summary = {}

        # Basic info
        summary['total_records'] = len(df)
        summary['total_columns'] = len(df.columns)

        # Numeric columns summary
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            summary['numeric_summary'] = df[numeric_cols].describe().to_dict()

        # Categorical columns summary
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        summary['categorical_summary'] = {}
        for col in categorical_cols:
            summary['categorical_summary'][col] = {
                'unique_count': df[col].nunique(),
                'top_values': df[col].value_counts().head().to_dict(),
                'missing_count': df[col].isnull().sum()
            }

        # Missing data summary
        summary['missing_data'] = df.isnull().sum().to_dict()

        # Group by summary if specified
        if group_by and group_by in df.columns:
            summary['group_by_summary'] = df.groupby(group_by).size().to_dict()

        return summary

    except Exception as e:
        logger.error(f"Failed to create summary statistics: {e}")
        return {}


def export_to_dict(obj: Any) -> Dict[str, Any]:
    """
    Convert various object types to dictionary for JSON serialization.

    Args:
        obj: Object to convert

    Returns:
        Dictionary representation
    """
    if hasattr(obj, 'to_dict'):
        return obj.to_dict()
    elif isinstance(obj, pd.DataFrame):
        return obj.to_dict('records')
    elif isinstance(obj, pd.Series):
        return obj.to_dict()
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (datetime, pd.Timestamp)):
        return obj.isoformat()
    elif isinstance(obj, (np.integer, np.floating)):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: export_to_dict(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [export_to_dict(item) for item in obj]
    else:
        return obj