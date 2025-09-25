"""
Professional UI Components
==========================

Reusable Streamlit UI components with consistent styling and behavior.
Built using native Streamlit components without custom CSS.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from typing import Dict, Any, List, Optional, Union
import logging

from ..core.logging import get_logger

logger = get_logger(__name__)


class MetricsDisplay:
    """Professional metrics display component."""

    @staticmethod
    def render_kpi_row(metrics: List[Dict[str, Any]], columns: int = 4) -> None:
        """
        Render a row of KPI metrics using native Streamlit metrics.

        Args:
            metrics: List of metric dictionaries with keys: label, value, delta, help
            columns: Number of columns to display
        """
        if not metrics:
            return

        cols = st.columns(columns)

        for i, metric in enumerate(metrics[:columns]):
            with cols[i % columns]:
                st.metric(
                    label=metric.get('label', 'Metric'),
                    value=metric.get('value', 0),
                    delta=metric.get('delta'),
                    help=metric.get('help')
                )

    @staticmethod
    def render_summary_card(title: str, value: Union[str, int, float],
                           subtitle: str = None, icon: str = "📊") -> None:
        """
        Render a summary card using Streamlit containers.

        Args:
            title: Card title
            value: Main value to display
            subtitle: Optional subtitle
            icon: Optional icon
        """
        with st.container():
            st.markdown(f"### {icon} {title}")
            st.markdown(f"**{value}**")
            if subtitle:
                st.caption(subtitle)


class ChartsFactory:
    """Factory for creating professional charts with consistent styling."""

    def __init__(self):
        self.default_theme = {
            'paper_bgcolor': 'white',
            'plot_bgcolor': 'white',
            'font': {'family': 'Arial, sans-serif', 'size': 12},
            'colorway': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
        }

    def create_bar_chart(self, data: pd.DataFrame, x: str, y: str,
                        title: str, color: str = None,
                        height: int = 400) -> go.Figure:
        """
        Create a professional bar chart.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            title: Chart title
            color: Optional color column
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.bar(
                data,
                x=x,
                y=y,
                title=title,
                color=color,
                height=height,
                color_continuous_scale='viridis' if color else None
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title(),
                showlegend=bool(color)
            )

            return fig

        except Exception as e:
            logger.error(f"Bar chart creation failed: {e}")
            return self._create_error_figure("Bar chart creation failed")

    def create_line_chart(self, data: pd.DataFrame, x: str, y: str,
                         title: str, color: str = None,
                         height: int = 400) -> go.Figure:
        """
        Create a professional line chart.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            title: Chart title
            color: Optional color grouping column
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.line(
                data,
                x=x,
                y=y,
                title=title,
                color=color,
                height=height,
                markers=True
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title(),
                hovermode='x unified'
            )

            return fig

        except Exception as e:
            logger.error(f"Line chart creation failed: {e}")
            return self._create_error_figure("Line chart creation failed")

    def create_pie_chart(self, data: pd.DataFrame, values: str, names: str,
                        title: str, height: int = 400) -> go.Figure:
        """
        Create a professional pie chart.

        Args:
            data: Data DataFrame
            values: Values column name
            names: Names column name
            title: Chart title
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.pie(
                data,
                values=values,
                names=names,
                title=title,
                height=height
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                showlegend=True
            )

            fig.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='<b>%{label}</b><br>Value: %{value}<br>Percentage: %{percent}<extra></extra>'
            )

            return fig

        except Exception as e:
            logger.error(f"Pie chart creation failed: {e}")
            return self._create_error_figure("Pie chart creation failed")

    def create_scatter_plot(self, data: pd.DataFrame, x: str, y: str,
                           title: str, color: str = None, size: str = None,
                           height: int = 400) -> go.Figure:
        """
        Create a professional scatter plot.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            title: Chart title
            color: Optional color column
            size: Optional size column
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.scatter(
                data,
                x=x,
                y=y,
                title=title,
                color=color,
                size=size,
                height=height,
                hover_data=[col for col in data.columns if col not in [x, y, color, size]][:3]
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title()
            )

            return fig

        except Exception as e:
            logger.error(f"Scatter plot creation failed: {e}")
            return self._create_error_figure("Scatter plot creation failed")

    def create_histogram(self, data: pd.DataFrame, x: str, title: str,
                        bins: int = 30, height: int = 400) -> go.Figure:
        """
        Create a professional histogram.

        Args:
            data: Data DataFrame
            x: Column name for histogram
            title: Chart title
            bins: Number of bins
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.histogram(
                data,
                x=x,
                title=title,
                nbins=bins,
                height=height
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title='Count',
                bargap=0.1
            )

            return fig

        except Exception as e:
            logger.error(f"Histogram creation failed: {e}")
            return self._create_error_figure("Histogram creation failed")

    def create_heatmap(self, data: pd.DataFrame, x: str, y: str, z: str,
                      title: str, height: int = 400) -> go.Figure:
        """
        Create a professional heatmap.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            z: Z-axis (color) column name
            title: Chart title
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            # Create pivot table for heatmap
            pivot_data = data.pivot_table(values=z, index=y, columns=x, aggfunc='mean')

            fig = go.Figure(data=go.Heatmap(
                z=pivot_data.values,
                x=pivot_data.columns,
                y=pivot_data.index,
                colorscale='viridis',
                hovertemplate='<b>%{x}</b><br>%{y}<br>Value: %{z:.2f}<extra></extra>'
            ))

            fig.update_layout(
                **self.default_theme,
                title={'text': title, 'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title(),
                height=height
            )

            return fig

        except Exception as e:
            logger.error(f"Heatmap creation failed: {e}")
            return self._create_error_figure("Heatmap creation failed")

    def create_box_plot(self, data: pd.DataFrame, x: str, y: str,
                       title: str, height: int = 400) -> go.Figure:
        """
        Create a professional box plot.

        Args:
            data: Data DataFrame
            x: X-axis (category) column name
            y: Y-axis (numeric) column name
            title: Chart title
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.box(
                data,
                x=x,
                y=y,
                title=title,
                height=height
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title()
            )

            return fig

        except Exception as e:
            logger.error(f"Box plot creation failed: {e}")
            return self._create_error_figure("Box plot creation failed")

    def create_geo_map(self, data: pd.DataFrame, lat_col: str, lon_col: str,
                      color_col: str = None, size_col: str = None,
                      title: str = "Geographic Distribution",
                      height: int = 500) -> go.Figure:
        """
        Create a professional geographic map visualization.

        Args:
            data: Data DataFrame
            lat_col: Latitude column name
            lon_col: Longitude column name
            color_col: Optional color column
            size_col: Optional size column
            title: Map title
            height: Map height

        Returns:
            Plotly figure
        """
        try:
            # Filter out invalid coordinates
            valid_data = data.dropna(subset=[lat_col, lon_col])
            if valid_data.empty:
                return self._create_error_figure("No valid coordinate data available")

            fig = px.scatter_mapbox(
                valid_data,
                lat=lat_col,
                lon=lon_col,
                color=color_col,
                size=size_col,
                title=title,
                height=height,
                hover_data=[col for col in data.columns if col not in [lat_col, lon_col]][:5],
                mapbox_style="open-street-map"
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                mapbox=dict(
                    center=dict(
                        lat=valid_data[lat_col].mean(),
                        lon=valid_data[lon_col].mean()
                    ),
                    zoom=1
                )
            )

            return fig

        except Exception as e:
            logger.error(f"Geo map creation failed: {e}")
            return self._create_error_figure("Geo map creation failed")

    def create_density_map(self, data: pd.DataFrame, lat_col: str, lon_col: str,
                          title: str = "Event Density Map",
                          height: int = 500) -> go.Figure:
        """
        Create a density heatmap for geographic data.

        Args:
            data: Data DataFrame
            lat_col: Latitude column name
            lon_col: Longitude column name
            title: Map title
            height: Map height

        Returns:
            Plotly figure
        """
        try:
            # Filter out invalid coordinates
            valid_data = data.dropna(subset=[lat_col, lon_col])
            if valid_data.empty:
                return self._create_error_figure("No valid coordinate data available")

            fig = px.density_mapbox(
                valid_data,
                lat=lat_col,
                lon=lon_col,
                title=title,
                height=height,
                mapbox_style="open-street-map",
                radius=15
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                mapbox=dict(
                    center=dict(
                        lat=valid_data[lat_col].mean(),
                        lon=valid_data[lon_col].mean()
                    ),
                    zoom=1
                )
            )

            return fig

        except Exception as e:
            logger.error(f"Density map creation failed: {e}")
            return self._create_error_figure("Density map creation failed")

    def create_cluster_scatter(self, data: pd.DataFrame, x: str, y: str,
                              cluster_col: str, title: str,
                              height: int = 400) -> go.Figure:
        """
        Create a scatter plot with cluster visualization.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            cluster_col: Cluster assignment column
            title: Chart title
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.scatter(
                data,
                x=x,
                y=y,
                color=cluster_col,
                title=title,
                height=height,
                color_discrete_sequence=px.colors.qualitative.Set3
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                xaxis_title=x.replace('_', ' ').title(),
                yaxis_title=y.replace('_', ' ').title()
            )

            return fig

        except Exception as e:
            logger.error(f"Cluster scatter creation failed: {e}")
            return self._create_error_figure("Cluster scatter creation failed")

    def create_3d_cluster_plot(self, data: pd.DataFrame, x: str, y: str, z: str,
                               cluster_col: str, title: str,
                               height: int = 500) -> go.Figure:
        """
        Create a 3D scatter plot with cluster visualization.

        Args:
            data: Data DataFrame
            x: X-axis column name
            y: Y-axis column name
            z: Z-axis column name
            cluster_col: Cluster assignment column
            title: Chart title
            height: Chart height

        Returns:
            Plotly figure
        """
        try:
            fig = px.scatter_3d(
                data,
                x=x,
                y=y,
                z=z,
                color=cluster_col,
                title=title,
                height=height,
                color_discrete_sequence=px.colors.qualitative.Set3
            )

            fig.update_layout(
                **self.default_theme,
                title={'x': 0.02, 'xanchor': 'left'},
                scene=dict(
                    xaxis_title=x.replace('_', ' ').title(),
                    yaxis_title=y.replace('_', ' ').title(),
                    zaxis_title=z.replace('_', ' ').title()
                )
            )

            return fig

        except Exception as e:
            logger.error(f"3D cluster plot creation failed: {e}")
            return self._create_error_figure("3D cluster plot creation failed")

    def _create_error_figure(self, error_message: str) -> go.Figure:
        """Create a figure showing an error message."""
        fig = go.Figure()
        fig.add_annotation(
            text=f"⚠️ {error_message}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False,
            font=dict(size=16, color="red")
        )
        fig.update_layout(
            **self.default_theme,
            title="Chart Error",
            xaxis={'visible': False},
            yaxis={'visible': False}
        )
        return fig


class DataTable:
    """Professional data table component."""

    @staticmethod
    def render_data_table(data: pd.DataFrame, title: str = "Data Table",
                         height: int = 400, use_container_width: bool = True) -> None:
        """
        Render a professional data table.

        Args:
            data: Data DataFrame
            title: Table title
            height: Table height
            use_container_width: Use full container width
        """
        if data.empty:
            st.warning("No data to display")
            return

        try:
            st.markdown(f"### {title}")
            st.dataframe(
                data,
                height=height,
                use_container_width=use_container_width
            )

            # Add data summary
            with st.expander("📊 Data Summary"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Records", len(data))
                with col2:
                    st.metric("Columns", len(data.columns))
                with col3:
                    memory_mb = data.memory_usage(deep=True).sum() / 1024 / 1024
                    st.metric("Memory Usage", f"{memory_mb:.2f} MB")

        except Exception as e:
            logger.error(f"Data table rendering failed: {e}")
            st.error("Failed to render data table")

    @staticmethod
    def render_summary_table(data: Dict[str, Any], title: str = "Summary") -> None:
        """
        Render a summary table from dictionary data.

        Args:
            data: Dictionary data
            title: Table title
        """
        if not data:
            st.warning("No summary data available")
            return

        try:
            st.markdown(f"### {title}")

            # Convert dict to DataFrame for display
            summary_df = pd.DataFrame(list(data.items()), columns=['Metric', 'Value'])

            st.dataframe(
                summary_df,
                use_container_width=True,
                hide_index=True
            )

        except Exception as e:
            logger.error(f"Summary table rendering failed: {e}")
            st.error("Failed to render summary table")


class FilterComponents:
    """Filter components for data selection."""

    @staticmethod
    def render_country_selector(countries: List[str], key: str = "country_filter") -> List[str]:
        """
        Render a country multi-selector.

        Args:
            countries: List of available countries
            key: Unique key for the component

        Returns:
            List of selected countries
        """
        return st.multiselect(
            "🌍 Select Countries:",
            options=sorted(countries),
            default=[],
            key=key,
            help="Select one or more countries to filter the data"
        )

    @staticmethod
    def render_event_type_selector(event_types: List[str], key: str = "event_type_filter") -> List[str]:
        """
        Render an event type multi-selector.

        Args:
            event_types: List of available event types
            key: Unique key for the component

        Returns:
            List of selected event types
        """
        return st.multiselect(
            "🌪️ Select Event Types:",
            options=sorted(event_types),
            default=[],
            key=key,
            help="Select one or more event types to filter the data"
        )

    @staticmethod
    def render_date_range_selector(min_date, max_date, key: str = "date_range_filter") -> tuple:
        """
        Render a date range selector.

        Args:
            min_date: Minimum available date
            max_date: Maximum available date
            key: Unique key for the component

        Returns:
            Tuple of (start_date, end_date)
        """
        return st.date_input(
            "📅 Select Date Range:",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            key=key,
            help="Select the date range for analysis"
        )

    @staticmethod
    def render_numeric_range_selector(min_val: float, max_val: float,
                                    label: str, key: str) -> tuple:
        """
        Render a numeric range selector.

        Args:
            min_val: Minimum value
            max_val: Maximum value
            label: Selector label
            key: Unique key for the component

        Returns:
            Tuple of (min_selected, max_selected)
        """
        return st.slider(
            label,
            min_value=min_val,
            max_value=max_val,
            value=(min_val, max_val),
            key=key,
            help=f"Select the range for {label.lower()}"
        )


class StatusComponents:
    """Status and information components."""

    @staticmethod
    def render_system_status(status_data: Dict[str, Any]) -> None:
        """
        Render system status information.

        Args:
            status_data: Dictionary containing status information
        """
        st.markdown("### 🔧 System Status")

        with st.container():
            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Data Status",
                    status_data.get('data_status', 'Unknown'),
                    help="Current data loading status"
                )
                st.metric(
                    "Records Loaded",
                    status_data.get('records_count', 0),
                    help="Total number of records in memory"
                )

            with col2:
                st.metric(
                    "Data Quality",
                    f"{status_data.get('data_quality_score', 0):.1%}",
                    help="Overall data quality assessment"
                )
                st.metric(
                    "Last Updated",
                    status_data.get('last_updated', 'Never'),
                    help="When the data was last refreshed"
                )

    @staticmethod
    def render_loading_indicator(message: str = "Loading...") -> None:
        """
        Render a loading indicator.

        Args:
            message: Loading message
        """
        with st.spinner(message):
            st.empty()

    @staticmethod
    def render_error_message(error: str, error_type: str = "Error") -> None:
        """
        Render an error message.

        Args:
            error: Error message
            error_type: Type of error
        """
        st.error(f"**{error_type}:** {error}")

    @staticmethod
    def render_warning_message(warning: str) -> None:
        """
        Render a warning message.

        Args:
            warning: Warning message
        """
        st.warning(warning)

    @staticmethod
    def render_info_message(info: str) -> None:
        """
        Render an information message.

        Args:
            info: Information message
        """
        st.info(info)

    @staticmethod
    def render_success_message(message: str) -> None:
        """
        Render a success message.

        Args:
            message: Success message
        """
        st.success(message)


class NavigationComponents:
    """Navigation components."""

    @staticmethod
    def render_sidebar_navigation(pages: List[Dict[str, str]], current_page: str) -> str:
        """
        Render sidebar navigation.

        Args:
            pages: List of page dictionaries with 'name' and 'icon' keys
            current_page: Currently selected page

        Returns:
            Selected page name
        """
        st.sidebar.markdown("## 🌍 Climate Intelligence")

        selected_page = st.sidebar.radio(
            "Navigate to:",
            options=[page['name'] for page in pages],
            index=[page['name'] for page in pages].index(current_page) if current_page in [page['name'] for page in pages] else 0,
            format_func=lambda x: f"{next(p['icon'] for p in pages if p['name'] == x)} {x}"
        )

        return selected_page

    @staticmethod
    def render_tab_navigation(tabs: List[str], key: str = "tab_navigation") -> str:
        """
        Render tab navigation.

        Args:
            tabs: List of tab names
            key: Unique key for the component

        Returns:
            Selected tab name
        """
        selected_tab = st.tabs(tabs)
        return selected_tab


# Global instances for easy access
metrics_display = MetricsDisplay()
charts_factory = ChartsFactory()
data_table = DataTable()
filter_components = FilterComponents()
status_components = StatusComponents()
navigation_components = NavigationComponents()