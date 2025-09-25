"""
Professional Data Service
=========================

High-performance data loading, processing, and analytics service
with caching, validation, and error handling.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from functools import lru_cache
import logging

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from scipy import stats

from ..core.exceptions import DataLoadError, DataValidationError, AnalyticsError
from ..core.logging import PerformanceLogger, get_logger
from ..models.climate import ClimateEvent, CountryStatistics, GlobalAnalytics, FilterCriteria

logger = get_logger(__name__)


class DataService:
    """
    Professional data service for climate intelligence analytics.

    Provides high-performance data loading, processing, validation,
    and analytics with intelligent caching and error handling.
    """

    def __init__(self, config_manager):
        self.config = config_manager
        self.data_config = config_manager.get_data_config()
        self._raw_data: Optional[pd.DataFrame] = None
        self._processed_data: Optional[pd.DataFrame] = None
        self._analytics_cache: Dict[str, Any] = {}

        # Performance metrics
        self._last_load_time: Optional[datetime] = None
        self._data_quality_score: float = 0.0

    @property
    def is_data_loaded(self) -> bool:
        """Check if data is loaded and available."""
        return self._processed_data is not None and not self._processed_data.empty

    def load_climate_data(self, force_reload: bool = False) -> pd.DataFrame:
        """
        Load and process climate data with intelligent caching.

        Args:
            force_reload: Force reload even if data is cached

        Returns:
            Processed climate data DataFrame

        Raises:
            DataLoadError: If data loading fails
        """
        with PerformanceLogger("Data Loading", logger):
            try:
                # Check cache validity
                if not force_reload and self._is_cache_valid():
                    logger.debug("Using cached data")
                    return self._processed_data

                # Load raw data
                self._load_raw_data()

                # Process and validate data
                self._processed_data = self._process_data(self._raw_data)
                self._validate_data(self._processed_data)

                # Update cache timestamp
                self._last_load_time = datetime.now()

                # Calculate data quality score
                self._data_quality_score = self._calculate_data_quality_score(self._processed_data)

                logger.info(f"Data loaded successfully: {len(self._processed_data)} records")
                logger.info(f"Data quality score: {self._data_quality_score:.2f}")

                return self._processed_data

            except Exception as e:
                logger.error(f"Data loading failed: {e}")
                raise DataLoadError(f"Failed to load climate data: {str(e)}")

    def _load_raw_data(self) -> None:
        """Load raw data from source file."""
        source_path = Path(self.data_config.source_file)

        if not source_path.exists():
            raise DataLoadError(f"Data file not found: {source_path}")

        try:
            # Load with optimized settings
            self._raw_data = pd.read_csv(
                source_path,
                encoding='utf-8',
                low_memory=False,
                nrows=self.data_config.max_rows
            )
            logger.debug(f"Raw data loaded: {len(self._raw_data)} rows, {len(self._raw_data.columns)} columns")

        except Exception as e:
            raise DataLoadError(f"Failed to read CSV file: {str(e)}")

    def _process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process raw data with cleaning, enrichment, and optimization."""
        try:
            # Create a copy to avoid modifying original data
            processed_df = df.copy()

            # Data cleaning
            processed_df = self._clean_data(processed_df)

            # Data enrichment
            processed_df = self._enrich_data(processed_df)

            # Data optimization
            processed_df = self._optimize_data_types(processed_df)

            return processed_df

        except Exception as e:
            raise DataLoadError(f"Data processing failed: {str(e)}")

    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize data."""
        # Remove duplicates
        initial_rows = len(df)
        df = df.drop_duplicates()
        removed_duplicates = initial_rows - len(df)
        if removed_duplicates > 0:
            logger.info(f"Removed {removed_duplicates} duplicate rows")

        # Handle missing values strategically
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if col in ['deaths', 'affected_population', 'economic_impact_million_usd']:
                df[col] = df[col].fillna(0)
            else:
                df[col] = df[col].fillna(df[col].median())

        # Clean text columns
        text_columns = df.select_dtypes(include=['object']).columns
        for col in text_columns:
            if col not in ['date', 'end_date']:
                df[col] = df[col].fillna('Unknown').astype(str).str.strip()

        # Standardize date formats
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
        if 'end_date' in df.columns:
            df['end_date'] = pd.to_datetime(df['end_date'], errors='coerce')

        return df

    def _enrich_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enrich data with derived metrics and features."""
        try:
            # Add temporal features
            if 'date' in df.columns:
                df['Year'] = df['date'].dt.year
                df['Month'] = df['date'].dt.month
                df['Quarter'] = df['date'].dt.quarter
                df['Day_of_Year'] = df['date'].dt.dayofyear

            # Add impact severity classifications
            if 'deaths' in df.columns:
                df['Death_Severity'] = pd.cut(
                    df['deaths'],
                    bins=[-1, 0, 10, 100, 1000, float('inf')],
                    labels=['None', 'Low', 'Moderate', 'High', 'Extreme']
                )

            if 'economic_impact_million_usd' in df.columns:
                df['Damage_Severity'] = pd.cut(
                    df['economic_impact_million_usd'],
                    bins=[-1, 0, 1000000, 100000000, 1000000000, float('inf')],
                    labels=['None', 'Low', 'Moderate', 'High', 'Extreme']
                )

            # Add risk indicators
            df['Risk_Score'] = self._calculate_risk_scores(df)
            df['Risk_Level'] = pd.cut(
                df['Risk_Score'],
                bins=[0, 0.25, 0.5, 0.75, 1.0],
                labels=['Low', 'Moderate', 'High', 'Extreme']
            )

            return df

        except Exception as e:
            logger.warning(f"Data enrichment partially failed: {e}")
            return df

    def _calculate_risk_scores(self, df: pd.DataFrame) -> pd.Series:
        """Calculate composite risk scores."""
        try:
            # Normalize components (0-1 scale)
            death_norm = (df.get('deaths', 0) / (df.get('deaths', 0).max() + 1e-6))
            affected_norm = (df.get('affected_population', 0) / (df.get('affected_population', 0).max() + 1e-6))
            damage_norm = (df.get('economic_impact_million_usd', 0) / (df.get('economic_impact_million_usd', 0).max() + 1e-6))

            # Weighted composite score
            risk_score = (0.4 * death_norm + 0.3 * affected_norm + 0.3 * damage_norm)

            return risk_score.fillna(0).clip(0, 1)

        except Exception:
            return pd.Series([0.0] * len(df))

    def _optimize_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimize data types for memory efficiency."""
        try:
            # Convert integers where appropriate
            int_columns = ['deaths', 'affected_population']
            for col in int_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype('int64')

            # Convert floats where appropriate
            float_columns = ['economic_impact_million_usd', 'Risk_Score']
            for col in float_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0).astype('float64')

            # Convert to category for repeated strings
            category_columns = ['country', 'event_type', 'region', 'subregion']
            for col in category_columns:
                if col in df.columns and df[col].dtype == 'object':
                    df[col] = df[col].astype('category')

            return df

        except Exception as e:
            logger.warning(f"Data type optimization failed: {e}")
            return df

    def _validate_data(self, df: pd.DataFrame) -> None:
        """Validate processed data quality and completeness."""
        if df.empty:
            raise DataValidationError("Processed data is empty")

        required_columns = ['country', 'event_type']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise DataValidationError(f"Missing required columns: {missing_columns}")

        # Check data quality thresholds
        missing_percentage = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        if missing_percentage > 50:
            logger.warning(f"High missing data percentage: {missing_percentage:.1f}%")

        logger.debug("Data validation completed successfully")

    def _is_cache_valid(self) -> bool:
        """Check if cached data is still valid."""
        if not self.is_data_loaded or not self._last_load_time:
            return False

        if not self.data_config.cache_enabled:
            return False

        cache_age = (datetime.now() - self._last_load_time).total_seconds()
        return cache_age < self.data_config.cache_ttl

    def _calculate_data_quality_score(self, df: pd.DataFrame) -> float:
        """Calculate overall data quality score (0-1)."""
        try:
            scores = []

            # Completeness score
            completeness = 1 - (df.isnull().sum().sum() / (len(df) * len(df.columns)))
            scores.append(completeness)

            # Consistency score (no duplicates)
            if len(df) > 0:
                consistency = 1 - (df.duplicated().sum() / len(df))
                scores.append(consistency)

            # Validity score (valid dates, non-negative numbers)
            validity_checks = []
            if 'date' in df.columns:
                valid_dates = df['date'].notna().mean()
                validity_checks.append(valid_dates)

            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if 'Total' in col or 'No' in col:
                    non_negative = (df[col] >= 0).mean()
                    validity_checks.append(non_negative)

            if validity_checks:
                scores.append(np.mean(validity_checks))

            return np.mean(scores)

        except Exception:
            return 0.5  # Default score if calculation fails

    @lru_cache(maxsize=128)
    def get_analytics(self, cache_key: str = None) -> Dict[str, Any]:
        """
        Get comprehensive analytics with intelligent caching.

        Args:
            cache_key: Optional cache key for analytics

        Returns:
            Comprehensive analytics dictionary
        """
        if not self.is_data_loaded:
            self.load_climate_data()

        cache_key = cache_key or "default"

        with PerformanceLogger("Analytics Computation", logger):
            try:
                analytics = {
                    'global_overview': self._calculate_global_overview(),
                    'country_statistics': self._calculate_country_statistics(),
                    'regional_analysis': self._calculate_regional_analysis(),
                    'temporal_trends': self._calculate_temporal_trends(),
                    'risk_analytics': self._calculate_risk_analytics(),
                    'event_analytics': self._calculate_event_analytics(),
                }

                self._analytics_cache[cache_key] = analytics
                return analytics

            except Exception as e:
                logger.error(f"Analytics computation failed: {e}")
                raise AnalyticsError(f"Failed to compute analytics: {str(e)}")

    def _calculate_global_overview(self) -> Dict[str, Any]:
        """Calculate global overview statistics."""
        df = self._processed_data

        return {
            'total_events': len(df),
            'total_countries': df['country'].nunique(),
            'total_deaths': df.get('deaths', pd.Series([0])).sum(),
            'total_affected': df.get('affected_population', pd.Series([0])).sum(),
            'total_damage': df.get('economic_impact_million_usd', pd.Series([0])).sum(),
            'date_range': self._get_date_range(df),
            'most_affected_country': self._get_most_affected_country(df),
            'deadliest_event_type': self._get_deadliest_event_type(df),
            'data_quality_score': self._data_quality_score,
            'last_updated': self._last_load_time.isoformat() if self._last_load_time else None,
        }

    def _calculate_country_statistics(self) -> List[Dict[str, Any]]:
        """Calculate country-level statistics."""
        df = self._processed_data

        country_stats = []
        for country in df['country'].unique():
            country_data = df[df['country'] == country]

            stats = {
                'country': country,
                'region': country_data.get('region', pd.Series(['Unknown'])).iloc[0] if not country_data.empty else 'Unknown',
                'total_events': len(country_data),
                'total_deaths': country_data.get('deaths', pd.Series([0])).sum(),
                'total_affected': country_data.get('affected_population', pd.Series([0])).sum(),
                'total_damage': country_data.get('economic_impact_million_usd', pd.Series([0])).sum(),
                'risk_score': country_data.get('Risk_Score', pd.Series([0])).mean(),
                'dominant_event_type': country_data.get('event_type', pd.Series(['Unknown'])).mode().iloc[0] if not country_data.empty else 'Unknown',
            }

            country_stats.append(stats)

        return sorted(country_stats, key=lambda x: x['total_events'], reverse=True)

    def _calculate_regional_analysis(self) -> Dict[str, Any]:
        """Calculate regional analysis."""
        df = self._processed_data

        if 'region' not in df.columns:
            return {}

        regional_stats = {}
        for region in df['region'].unique():
            if pd.isna(region):
                continue

            region_data = df[df['region'] == region]
            regional_stats[region] = {
                'total_events': len(region_data),
                'countries': region_data['country'].nunique(),
                'total_deaths': region_data.get('deaths', pd.Series([0])).sum(),
                'total_damage': region_data.get('economic_impact_million_usd', pd.Series([0])).sum(),
                'avg_risk_score': region_data.get('Risk_Score', pd.Series([0])).mean(),
            }

        return regional_stats

    def _calculate_temporal_trends(self) -> Dict[str, Any]:
        """Calculate temporal trends and patterns."""
        df = self._processed_data

        if 'date' not in df.columns:
            return {}

        # Filter out invalid dates
        df_with_dates = df.dropna(subset=['date'])

        if df_with_dates.empty:
            return {}

        return {
            'yearly_trends': df_with_dates.groupby('Year').size().to_dict(),
            'monthly_patterns': df_with_dates.groupby('Month').size().to_dict(),
            'seasonal_trends': df_with_dates.groupby('Quarter').size().to_dict(),
            'event_frequency_trend': self._calculate_frequency_trend(df_with_dates),
        }

    def _calculate_risk_analytics(self) -> Dict[str, Any]:
        """Calculate comprehensive risk analytics."""
        df = self._processed_data

        if 'Risk_Score' not in df.columns:
            return {}

        return {
            'risk_distribution': df['Risk_Level'].value_counts().to_dict() if 'Risk_Level' in df.columns else {},
            'high_risk_countries': self._get_high_risk_countries(df),
            'risk_correlations': self._calculate_risk_correlations(df),
        }

    def _calculate_event_analytics(self) -> Dict[str, Any]:
        """Calculate event type analytics."""
        df = self._processed_data

        if 'event_type' not in df.columns:
            return {}

        return {
            'event_type_distribution': df['event_type'].value_counts().to_dict(),
            'deadliest_events': self._get_deadliest_events(df),
            'most_damaging_events': self._get_most_damaging_events(df),
        }

    # Helper methods
    def _get_date_range(self, df: pd.DataFrame) -> Tuple[str, str]:
        """Get data date range."""
        if 'date' in df.columns:
            date_col = df['date'].dropna()
            if not date_col.empty:
                return (date_col.min().strftime('%Y-%m-%d'), date_col.max().strftime('%Y-%m-%d'))
        return ('Unknown', 'Unknown')

    def _get_most_affected_country(self, df: pd.DataFrame) -> str:
        """Get country with most events."""
        if 'country' in df.columns:
            return df['country'].value_counts().index[0] if not df.empty else 'Unknown'
        return 'Unknown'

    def _get_deadliest_event_type(self, df: pd.DataFrame) -> str:
        """Get deadliest event type."""
        if 'event_type' in df.columns and 'deaths' in df.columns:
            event_deaths = df.groupby('event_type')['deaths'].sum()
            return event_deaths.idxmax() if not event_deaths.empty else 'Unknown'
        return 'Unknown'

    def _calculate_frequency_trend(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate event frequency trends."""
        try:
            yearly_counts = df.groupby('Year').size()
            if len(yearly_counts) < 2:
                return {'trend': 0.0, 'correlation': 0.0}

            years = yearly_counts.index.values
            counts = yearly_counts.values

            # Calculate linear trend
            slope, intercept, r_value, p_value, std_err = stats.linregress(years, counts)

            return {
                'trend': slope,
                'correlation': r_value,
                'p_value': p_value,
            }
        except Exception:
            return {'trend': 0.0, 'correlation': 0.0}

    def _get_high_risk_countries(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Get countries with highest risk scores."""
        try:
            country_risk = df.groupby('country')['Risk_Score'].mean().sort_values(ascending=False)
            return [
                {'country': country, 'risk_score': score}
                for country, score in country_risk.head(10).items()
            ]
        except Exception:
            return []

    def _calculate_risk_correlations(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate risk factor correlations."""
        try:
            numeric_columns = ['deaths', 'affected_population', 'economic_impact_million_usd', 'Risk_Score']
            available_columns = [col for col in numeric_columns if col in df.columns]

            if len(available_columns) < 2:
                return {}

            correlations = df[available_columns].corr()['Risk_Score'].to_dict()
            return {k: v for k, v in correlations.items() if k != 'Risk_Score' and not pd.isna(v)}
        except Exception:
            return {}

    def _get_deadliest_events(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Get deadliest individual events."""
        try:
            if 'deaths' not in df.columns:
                return []

            deadliest = df.nlargest(5, 'deaths')
            return [
                {
                    'country': row.get('country', 'Unknown'),
                    'event_type': row.get('event_type', 'Unknown'),
                    'deaths': row.get('deaths', 0),
                    'date': row.get('date', pd.NaT).strftime('%Y-%m-%d') if pd.notna(row.get('date')) else 'Unknown'
                }
                for _, row in deadliest.iterrows()
            ]
        except Exception:
            return []

    def _get_most_damaging_events(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Get most economically damaging events."""
        try:
            if 'economic_impact_million_usd' not in df.columns:
                return []

            most_damaging = df.nlargest(5, 'economic_impact_million_usd')
            return [
                {
                    'country': row.get('country', 'Unknown'),
                    'event_type': row.get('event_type', 'Unknown'),
                    'damage': row.get('economic_impact_million_usd', 0),
                    'date': row.get('date', pd.NaT).strftime('%Y-%m-%d') if pd.notna(row.get('date')) else 'Unknown'
                }
                for _, row in most_damaging.iterrows()
            ]
        except Exception:
            return []

    def get_filtered_data(self, filters: FilterCriteria) -> pd.DataFrame:
        """
        Get filtered data based on criteria.

        Args:
            filters: FilterCriteria object with filtering parameters

        Returns:
            Filtered DataFrame
        """
        if not self.is_data_loaded:
            self.load_climate_data()

        df = self._processed_data.copy()

        try:
            # Apply filters
            if filters.countries:
                df = df[df['country'].isin(filters.countries)]

            if filters.event_types and 'event_type' in df.columns:
                df = df[df['event_type'].isin(filters.event_types)]

            if filters.date_start and 'date' in df.columns:
                df = df[df['date'] >= filters.date_start]

            if filters.date_end and 'date' in df.columns:
                df = df[df['date'] <= filters.date_end]

            if filters.min_deaths is not None and 'deaths' in df.columns:
                df = df[df['deaths'] >= filters.min_deaths]

            if filters.max_deaths is not None and 'deaths' in df.columns:
                df = df[df['deaths'] <= filters.max_deaths]

            if filters.min_damage is not None and 'economic_impact_million_usd' in df.columns:
                df = df[df['economic_impact_million_usd'] >= filters.min_damage]

            if filters.max_damage is not None and 'economic_impact_million_usd' in df.columns:
                df = df[df['economic_impact_million_usd'] <= filters.max_damage]

            if filters.regions and 'region' in df.columns:
                df = df[df['region'].isin(filters.regions)]

            return df

        except Exception as e:
            logger.error(f"Data filtering failed: {e}")
            return pd.DataFrame()  # Return empty DataFrame on error

    def get_data_summary(self) -> Dict[str, Any]:
        """Get comprehensive data summary and metadata."""
        if not self.is_data_loaded:
            return {'status': 'No data loaded'}

        df = self._processed_data

        return {
            'status': 'Loaded',
            'records': len(df),
            'columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'data_quality_score': self._data_quality_score,
            'missing_data_percentage': (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
            'date_range': self._get_date_range(df),
            'countries': df['country'].nunique() if 'country' in df.columns else 0,
            'event_types': df['event_type'].nunique() if 'event_type' in df.columns else 0,
            'last_updated': self._last_load_time.isoformat() if self._last_load_time else None,
        }

    def refresh_data(self) -> Dict[str, Any]:
        """Refresh data and return summary."""
        logger.info("Refreshing data...")
        self.load_climate_data(force_reload=True)
        return self.get_data_summary()