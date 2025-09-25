"""
Cluster Analysis Service
========================

Advanced clustering algorithms for climate event analysis including
geographic clustering, impact clustering, and temporal clustering.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, calinski_harabasz_score
from sklearn.decomposition import PCA
import logging

from ..core.logging import get_logger, PerformanceLogger
from ..core.exceptions import AnalyticsError

logger = get_logger(__name__)


class ClusterService:
    """
    Professional cluster analysis service for climate intelligence.

    Provides advanced clustering algorithms for geographic, impact,
    and temporal analysis of climate events.
    """

    def __init__(self):
        self.scaler = StandardScaler()
        self.clusters_cache: Dict[str, Any] = {}

    def perform_geographic_clustering(self, data: pd.DataFrame,
                                    n_clusters: int = 5,
                                    algorithm: str = "kmeans") -> Dict[str, Any]:
        """
        Perform geographic clustering based on latitude/longitude.

        Args:
            data: DataFrame with latitude and longitude columns
            n_clusters: Number of clusters for kmeans
            algorithm: Clustering algorithm ('kmeans', 'dbscan', 'hierarchical')

        Returns:
            Dictionary containing cluster results and analysis
        """
        with PerformanceLogger("Geographic Clustering", logger):
            try:
                # Filter valid coordinates
                geo_data = data.dropna(subset=['latitude', 'longitude']).copy()
                if geo_data.empty:
                    return {"error": "No valid geographic data available"}

                # Prepare features
                features = geo_data[['latitude', 'longitude']].values
                features_scaled = self.scaler.fit_transform(features)

                # Perform clustering
                cluster_results = self._apply_clustering_algorithm(
                    features_scaled, n_clusters, algorithm
                )

                # Add cluster labels to data
                geo_data['geo_cluster'] = cluster_results['labels']

                # Calculate cluster statistics
                cluster_stats = self._calculate_geo_cluster_stats(geo_data)

                # Calculate cluster quality metrics
                if len(set(cluster_results['labels'])) > 1:
                    silhouette_avg = silhouette_score(features_scaled, cluster_results['labels'])
                    calinski_harabasz = calinski_harabasz_score(features_scaled, cluster_results['labels'])
                else:
                    silhouette_avg = 0.0
                    calinski_harabasz = 0.0

                return {
                    'clustered_data': geo_data,
                    'cluster_centers': cluster_results.get('centers'),
                    'cluster_stats': cluster_stats,
                    'n_clusters': len(set(cluster_results['labels'])),
                    'silhouette_score': silhouette_avg,
                    'calinski_harabasz_score': calinski_harabasz,
                    'algorithm_used': algorithm
                }

            except Exception as e:
                logger.error(f"Geographic clustering failed: {e}")
                raise AnalyticsError(f"Geographic clustering failed: {str(e)}")

    def perform_impact_clustering(self, data: pd.DataFrame,
                                 features: List[str] = None,
                                 n_clusters: int = 4,
                                 algorithm: str = "kmeans") -> Dict[str, Any]:
        """
        Perform impact-based clustering using damage metrics.

        Args:
            data: DataFrame with impact metrics
            features: List of feature columns to use for clustering
            n_clusters: Number of clusters for kmeans
            algorithm: Clustering algorithm

        Returns:
            Dictionary containing cluster results and analysis
        """
        with PerformanceLogger("Impact Clustering", logger):
            try:
                if features is None:
                    features = ['deaths', 'affected_population', 'economic_impact_million_usd']

                # Filter data with valid features
                available_features = [f for f in features if f in data.columns]
                if not available_features:
                    return {"error": f"None of the specified features {features} are available"}

                cluster_data = data.dropna(subset=available_features).copy()
                if cluster_data.empty:
                    return {"error": "No valid impact data available"}

                # Prepare features
                feature_values = cluster_data[available_features].values

                # Handle potential log transformation for skewed data
                feature_values_log = np.log1p(np.abs(feature_values))
                features_scaled = self.scaler.fit_transform(feature_values_log)

                # Perform clustering
                cluster_results = self._apply_clustering_algorithm(
                    features_scaled, n_clusters, algorithm
                )

                # Add cluster labels to data
                cluster_data['impact_cluster'] = cluster_results['labels']

                # Calculate cluster statistics
                cluster_stats = self._calculate_impact_cluster_stats(cluster_data, available_features)

                # Calculate quality metrics
                if len(set(cluster_results['labels'])) > 1:
                    silhouette_avg = silhouette_score(features_scaled, cluster_results['labels'])
                    calinski_harabasz = calinski_harabasz_score(features_scaled, cluster_results['labels'])
                else:
                    silhouette_avg = 0.0
                    calinski_harabasz = 0.0

                return {
                    'clustered_data': cluster_data,
                    'cluster_centers': cluster_results.get('centers'),
                    'cluster_stats': cluster_stats,
                    'n_clusters': len(set(cluster_results['labels'])),
                    'silhouette_score': silhouette_avg,
                    'calinski_harabasz_score': calinski_harabasz,
                    'features_used': available_features,
                    'algorithm_used': algorithm
                }

            except Exception as e:
                logger.error(f"Impact clustering failed: {e}")
                raise AnalyticsError(f"Impact clustering failed: {str(e)}")

    def perform_temporal_clustering(self, data: pd.DataFrame,
                                   time_features: List[str] = None,
                                   n_clusters: int = 4) -> Dict[str, Any]:
        """
        Perform temporal clustering based on time patterns.

        Args:
            data: DataFrame with temporal data
            time_features: List of time-based features
            n_clusters: Number of clusters

        Returns:
            Dictionary containing cluster results and analysis
        """
        with PerformanceLogger("Temporal Clustering", logger):
            try:
                if time_features is None:
                    time_features = ['year', 'month', 'duration_days']

                # Filter data with valid time features
                available_features = [f for f in time_features if f in data.columns]
                if not available_features:
                    return {"error": f"None of the specified time features {time_features} are available"}

                cluster_data = data.dropna(subset=available_features).copy()
                if cluster_data.empty:
                    return {"error": "No valid temporal data available"}

                # Add derived temporal features if date is available
                if 'date' in cluster_data.columns:
                    cluster_data['date'] = pd.to_datetime(cluster_data['date'], errors='coerce')
                    cluster_data = cluster_data.dropna(subset=['date'])

                    if not cluster_data.empty:
                        cluster_data['day_of_year'] = cluster_data['date'].dt.dayofyear
                        cluster_data['quarter'] = cluster_data['date'].dt.quarter

                        # Add cyclic encoding for seasonal patterns
                        cluster_data['month_sin'] = np.sin(2 * np.pi * cluster_data['month'] / 12)
                        cluster_data['month_cos'] = np.cos(2 * np.pi * cluster_data['month'] / 12)

                        available_features.extend(['month_sin', 'month_cos'])

                # Prepare features
                feature_values = cluster_data[available_features].values
                features_scaled = self.scaler.fit_transform(feature_values)

                # Perform clustering
                cluster_results = self._apply_clustering_algorithm(
                    features_scaled, n_clusters, "kmeans"
                )

                # Add cluster labels to data
                cluster_data['temporal_cluster'] = cluster_results['labels']

                # Calculate cluster statistics
                cluster_stats = self._calculate_temporal_cluster_stats(cluster_data, available_features)

                # Calculate quality metrics
                if len(set(cluster_results['labels'])) > 1:
                    silhouette_avg = silhouette_score(features_scaled, cluster_results['labels'])
                    calinski_harabasz = calinski_harabasz_score(features_scaled, cluster_results['labels'])
                else:
                    silhouette_avg = 0.0
                    calinski_harabasz = 0.0

                return {
                    'clustered_data': cluster_data,
                    'cluster_centers': cluster_results.get('centers'),
                    'cluster_stats': cluster_stats,
                    'n_clusters': len(set(cluster_results['labels'])),
                    'silhouette_score': silhouette_avg,
                    'calinski_harabasz_score': calinski_harabasz,
                    'features_used': available_features
                }

            except Exception as e:
                logger.error(f"Temporal clustering failed: {e}")
                raise AnalyticsError(f"Temporal clustering failed: {str(e)}")

    def find_optimal_clusters(self, data: pd.DataFrame, features: List[str],
                             max_clusters: int = 10) -> Dict[str, Any]:
        """
        Find optimal number of clusters using elbow method and silhouette analysis.

        Args:
            data: DataFrame with features
            features: List of feature columns
            max_clusters: Maximum number of clusters to test

        Returns:
            Dictionary with optimization results
        """
        try:
            # Prepare data
            cluster_data = data.dropna(subset=features)
            if cluster_data.empty:
                return {"error": "No valid data for optimization"}

            feature_values = cluster_data[features].values
            features_scaled = self.scaler.fit_transform(feature_values)

            # Test different cluster numbers
            k_range = range(2, min(max_clusters + 1, len(cluster_data)))
            inertias = []
            silhouette_scores = []

            for k in k_range:
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                labels = kmeans.fit_predict(features_scaled)

                inertias.append(kmeans.inertia_)
                silhouette_scores.append(silhouette_score(features_scaled, labels))

            # Find optimal k using elbow method (simple approach)
            optimal_k = k_range[np.argmax(silhouette_scores)]

            return {
                'k_range': list(k_range),
                'inertias': inertias,
                'silhouette_scores': silhouette_scores,
                'optimal_k': optimal_k,
                'max_silhouette': max(silhouette_scores)
            }

        except Exception as e:
            logger.error(f"Cluster optimization failed: {e}")
            return {"error": f"Cluster optimization failed: {str(e)}"}

    def _apply_clustering_algorithm(self, features_scaled: np.ndarray,
                                   n_clusters: int, algorithm: str) -> Dict[str, Any]:
        """Apply the specified clustering algorithm."""
        try:
            if algorithm.lower() == "kmeans":
                clusterer = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                labels = clusterer.fit_predict(features_scaled)
                centers = clusterer.cluster_centers_
                return {"labels": labels, "centers": centers}

            elif algorithm.lower() == "dbscan":
                clusterer = DBSCAN(eps=0.5, min_samples=5)
                labels = clusterer.fit_predict(features_scaled)
                return {"labels": labels, "centers": None}

            elif algorithm.lower() == "hierarchical":
                clusterer = AgglomerativeClustering(n_clusters=n_clusters)
                labels = clusterer.fit_predict(features_scaled)
                return {"labels": labels, "centers": None}

            else:
                raise ValueError(f"Unknown clustering algorithm: {algorithm}")

        except Exception as e:
            logger.error(f"Clustering algorithm failed: {e}")
            raise

    def _calculate_geo_cluster_stats(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calculate statistics for geographic clusters."""
        cluster_stats = {}

        for cluster_id in data['geo_cluster'].unique():
            if cluster_id == -1:  # DBSCAN noise points
                continue

            cluster_data = data[data['geo_cluster'] == cluster_id]

            cluster_stats[f"Cluster_{cluster_id}"] = {
                'size': len(cluster_data),
                'center_lat': cluster_data['latitude'].mean(),
                'center_lon': cluster_data['longitude'].mean(),
                'lat_range': cluster_data['latitude'].max() - cluster_data['latitude'].min(),
                'lon_range': cluster_data['longitude'].max() - cluster_data['longitude'].min(),
                'top_countries': cluster_data['country'].value_counts().head(3).to_dict(),
                'top_event_types': cluster_data['event_type'].value_counts().head(3).to_dict(),
                'total_impact': cluster_data.get('economic_impact_million_usd', pd.Series([0])).sum()
            }

        return cluster_stats

    def _calculate_impact_cluster_stats(self, data: pd.DataFrame, features: List[str]) -> Dict[str, Any]:
        """Calculate statistics for impact clusters."""
        cluster_stats = {}

        for cluster_id in data['impact_cluster'].unique():
            if cluster_id == -1:  # DBSCAN noise points
                continue

            cluster_data = data[data['impact_cluster'] == cluster_id]

            stats = {
                'size': len(cluster_data),
                'avg_features': {}
            }

            for feature in features:
                if feature in cluster_data.columns:
                    stats['avg_features'][feature] = {
                        'mean': cluster_data[feature].mean(),
                        'median': cluster_data[feature].median(),
                        'max': cluster_data[feature].max(),
                        'std': cluster_data[feature].std()
                    }

            stats['top_countries'] = cluster_data['country'].value_counts().head(3).to_dict()
            stats['top_event_types'] = cluster_data['event_type'].value_counts().head(3).to_dict()

            cluster_stats[f"Cluster_{cluster_id}"] = stats

        return cluster_stats

    def _calculate_temporal_cluster_stats(self, data: pd.DataFrame, features: List[str]) -> Dict[str, Any]:
        """Calculate statistics for temporal clusters."""
        cluster_stats = {}

        for cluster_id in data['temporal_cluster'].unique():
            if cluster_id == -1:  # DBSCAN noise points
                continue

            cluster_data = data[data['temporal_cluster'] == cluster_id]

            stats = {
                'size': len(cluster_data),
                'temporal_features': {}
            }

            # Basic temporal stats
            for feature in features:
                if feature in cluster_data.columns:
                    stats['temporal_features'][feature] = {
                        'mean': cluster_data[feature].mean(),
                        'median': cluster_data[feature].median(),
                        'range': [cluster_data[feature].min(), cluster_data[feature].max()]
                    }

            # Seasonal analysis if available
            if 'month' in cluster_data.columns:
                stats['seasonal_distribution'] = cluster_data['month'].value_counts().sort_index().to_dict()

            if 'year' in cluster_data.columns:
                stats['yearly_distribution'] = cluster_data['year'].value_counts().sort_index().to_dict()

            stats['top_countries'] = cluster_data['country'].value_counts().head(3).to_dict()
            stats['top_event_types'] = cluster_data['event_type'].value_counts().head(3).to_dict()

            cluster_stats[f"Cluster_{cluster_id}"] = stats

        return cluster_stats

    def perform_pca_analysis(self, data: pd.DataFrame, features: List[str],
                           n_components: int = 3) -> Dict[str, Any]:
        """
        Perform PCA analysis for dimensionality reduction and visualization.

        Args:
            data: DataFrame with features
            features: List of feature columns
            n_components: Number of principal components

        Returns:
            Dictionary with PCA results
        """
        try:
            # Prepare data
            cluster_data = data.dropna(subset=features)
            if cluster_data.empty:
                return {"error": "No valid data for PCA analysis"}

            feature_values = cluster_data[features].values
            features_scaled = self.scaler.fit_transform(feature_values)

            # Perform PCA
            pca = PCA(n_components=n_components)
            pca_result = pca.fit_transform(features_scaled)

            # Create result DataFrame
            pca_df = cluster_data.copy()
            for i in range(n_components):
                pca_df[f'PC{i+1}'] = pca_result[:, i]

            return {
                'pca_data': pca_df,
                'explained_variance_ratio': pca.explained_variance_ratio_.tolist(),
                'cumulative_variance': np.cumsum(pca.explained_variance_ratio_).tolist(),
                'components': pca.components_.tolist(),
                'feature_names': features,
                'n_components': n_components
            }

        except Exception as e:
            logger.error(f"PCA analysis failed: {e}")
            return {"error": f"PCA analysis failed: {str(e)}"}

    def get_cluster_recommendations(self, cluster_results: Dict[str, Any],
                                   cluster_type: str) -> List[str]:
        """
        Generate actionable recommendations based on cluster analysis.

        Args:
            cluster_results: Results from clustering analysis
            cluster_type: Type of clustering ('geographic', 'impact', 'temporal')

        Returns:
            List of recommendation strings
        """
        recommendations = []

        try:
            if cluster_results.get('error'):
                return [f"Cannot provide recommendations: {cluster_results['error']}"]

            n_clusters = cluster_results.get('n_clusters', 0)
            silhouette_score = cluster_results.get('silhouette_score', 0)

            # General quality assessment
            if silhouette_score > 0.7:
                recommendations.append(f"Excellent {cluster_type} clustering detected with {n_clusters} distinct groups")
            elif silhouette_score > 0.5:
                recommendations.append(f"Good {cluster_type} clustering with {n_clusters} groups identified")
            else:
                recommendations.append(f"Moderate {cluster_type} clustering - consider adjusting parameters")

            # Specific recommendations based on cluster type
            if cluster_type == 'geographic':
                recommendations.extend(self._get_geographic_recommendations(cluster_results))
            elif cluster_type == 'impact':
                recommendations.extend(self._get_impact_recommendations(cluster_results))
            elif cluster_type == 'temporal':
                recommendations.extend(self._get_temporal_recommendations(cluster_results))

        except Exception as e:
            logger.error(f"Recommendation generation failed: {e}")
            recommendations.append("Unable to generate recommendations due to analysis error")

        return recommendations

    def _get_geographic_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate geographic-specific recommendations."""
        recommendations = []
        cluster_stats = results.get('cluster_stats', {})

        if cluster_stats:
            # Find high-impact clusters
            high_impact_clusters = []
            for cluster_name, stats in cluster_stats.items():
                if stats.get('total_impact', 0) > 1000:  # Threshold in millions USD
                    high_impact_clusters.append((cluster_name, stats))

            if high_impact_clusters:
                recommendations.append("Focus emergency preparedness resources on high-impact geographic clusters")
                recommendations.append("Establish regional response centers in cluster centroids for optimal coverage")

        return recommendations

    def _get_impact_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate impact-specific recommendations."""
        recommendations = []
        # Implementation for impact-based recommendations
        recommendations.append("Develop targeted response strategies for each impact severity cluster")
        recommendations.append("Allocate resources proportionally to cluster impact levels")
        return recommendations

    def _get_temporal_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate temporal-specific recommendations."""
        recommendations = []
        # Implementation for temporal-based recommendations
        recommendations.append("Implement seasonal preparedness protocols based on temporal patterns")
        recommendations.append("Adjust monitoring intensity during high-risk time periods")
        return recommendations