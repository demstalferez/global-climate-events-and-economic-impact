"""
Application Pages
================

Professional page components for the Climate Intelligence Platform.
Each page is a self-contained module with clear responsibilities.
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

from ..services.data_service import DataService
from ..services.cluster_service import ClusterService
from ..models.climate import FilterCriteria
from ..core.logging import get_logger
from .components import (
    metrics_display, charts_factory, data_table, filter_components,
    status_components
)

logger = get_logger(__name__)


class HomePage:
    """Executive Dashboard and Overview Page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the executive dashboard page."""
        st.title("🌍 Climate Intelligence Platform")
        st.markdown("""
        **Professional climate event analysis and risk intelligence dashboard.**
        Real-time insights for strategic decision-making.
        """)

        try:
            # Load analytics
            with st.spinner("Loading executive intelligence..."):
                analytics = data_service.get_analytics()

            # Global Overview Section
            st.markdown("## 📊 Global Intelligence Overview")

            global_stats = analytics.get('global_overview', {})

            # Main KPIs
            kpi_metrics = [
                {
                    'label': "Total Events",
                    'value': f"{global_stats.get('total_events', 0):,}",
                    'help': "Total climate events recorded globally"
                },
                {
                    'label': "Countries Affected",
                    'value': f"{global_stats.get('total_countries', 0):,}",
                    'help': "Number of countries with recorded events"
                },
                {
                    'label': "Total Casualties",
                    'value': f"{global_stats.get('total_deaths', 0):,}",
                    'help': "Total lives lost due to climate events"
                },
                {
                    'label': "Economic Impact",
                    'value': f"${global_stats.get('total_damage', 0)/1e9:.1f}B",
                    'help': "Total economic damage in billions USD"
                }
            ]

            metrics_display.render_kpi_row(kpi_metrics, 4)

            # Quick Insights
            st.markdown("## 🔍 Key Insights")
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 🌍 Most Affected Country")
                st.metric(
                    label="Country",
                    value=global_stats.get('most_affected_country', 'Unknown'),
                    help="Country with the highest number of events"
                )

            with col2:
                st.markdown("### ⚠️ Deadliest Event Type")
                st.metric(
                    label="Event Type",
                    value=global_stats.get('deadliest_event_type', 'Unknown'),
                    help="Event type causing the most casualties"
                )

            # Event Type Distribution
            st.markdown("## 📈 Event Type Distribution")

            event_analytics = analytics.get('event_analytics', {})
            event_distribution = event_analytics.get('event_type_distribution', {})

            if event_distribution:
                event_df = pd.DataFrame(
                    list(event_distribution.items()),
                    columns=['Event Type', 'Count']
                )

                fig = charts_factory.create_pie_chart(
                    event_df,
                    values='Count',
                    names='Event Type',
                    title="Distribution of Climate Events by Type"
                )
                st.plotly_chart(fig, use_container_width=True)

            # Temporal Trends
            st.markdown("## 📅 Temporal Trends")

            temporal_data = analytics.get('temporal_trends', {})
            yearly_trends = temporal_data.get('yearly_trends', {})

            if yearly_trends:
                trend_df = pd.DataFrame(
                    list(yearly_trends.items()),
                    columns=['Year', 'Events']
                )
                trend_df['Year'] = trend_df['Year'].astype(int)
                trend_df = trend_df.sort_values('Year')

                fig = charts_factory.create_line_chart(
                    trend_df,
                    x='Year',
                    y='Events',
                    title="Climate Events Trend Over Time"
                )
                st.plotly_chart(fig, use_container_width=True)

            # System Status
            data_summary = data_service.get_data_summary()
            status_components.render_system_status({
                'data_status': data_summary.get('status', 'Unknown'),
                'records_count': data_summary.get('records', 0),
                'data_quality_score': data_summary.get('data_quality_score', 0),
                'last_updated': data_summary.get('last_updated', 'Never')
            })

        except Exception as e:
            logger.error(f"Homepage rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load executive dashboard. Please check data connectivity.",
                "Dashboard Error"
            )


class AnalyticsPage:
    """Advanced Analytics and Deep Insights Page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the analytics page."""
        st.title("📊 Advanced Analytics")
        st.markdown("Deep insights and statistical analysis of climate events.")

        try:
            # Load data and analytics
            data = data_service.load_climate_data()
            analytics = data_service.get_analytics()

            # Filter Section
            st.markdown("## 🔍 Analysis Filters")
            with st.expander("Filter Data", expanded=False):
                col1, col2, col3 = st.columns(3)

                with col1:
                    if 'country' in data.columns:
                        countries = data['country'].unique().tolist()
                        selected_countries = filter_components.render_country_selector(countries)

                with col2:
                    if 'event_type' in data.columns:
                        event_types = data['event_type'].unique().tolist()
                        selected_event_types = filter_components.render_event_type_selector(event_types)

                with col3:
                    if 'date' in data.columns:
                        date_range = data['date'].dropna()
                        if not date_range.empty:
                            min_date = date_range.min().date()
                            max_date = date_range.max().date()
                            selected_dates = filter_components.render_date_range_selector(min_date, max_date)

            # Country Analysis
            st.markdown("## 🌍 Country Risk Analysis")

            country_stats = analytics.get('country_statistics', [])
            if country_stats:
                # Top 10 countries by events
                country_df = pd.DataFrame(country_stats[:10])

                fig = charts_factory.create_bar_chart(
                    country_df,
                    x='country',
                    y='total_events',
                    title="Top 10 Countries by Number of Events",
                    color='total_events'
                )
                st.plotly_chart(fig, use_container_width=True)

                # Risk vs Events scatter plot
                if len(country_df) > 1:
                    fig_scatter = charts_factory.create_scatter_plot(
                        country_df,
                        x='total_events',
                        y='risk_score',
                        title="Country Risk Score vs Number of Events",
                        color='total_damage',
                        size='total_affected'
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)

            # Regional Analysis
            st.markdown("## 🗺️ Regional Analysis")

            regional_data = analytics.get('regional_analysis', {})
            if regional_data:
                region_df = pd.DataFrame.from_dict(regional_data, orient='index').reset_index()
                region_df.rename(columns={'index': 'Region'}, inplace=True)

                fig_region = charts_factory.create_bar_chart(
                    region_df,
                    x='Region',
                    y='total_events',
                    title="Events by Region",
                    color='total_damage'
                )
                st.plotly_chart(fig_region, use_container_width=True)

            # Temporal Analysis
            st.markdown("## 📈 Temporal Analysis")

            temporal_data = analytics.get('temporal_trends', {})

            col1, col2 = st.columns(2)

            with col1:
                monthly_data = temporal_data.get('monthly_patterns', {})
                if monthly_data:
                    monthly_df = pd.DataFrame(
                        list(monthly_data.items()),
                        columns=['Month', 'Events']
                    )
                    monthly_df['Month'] = monthly_df['Month'].astype(int)
                    monthly_df = monthly_df.sort_values('Month')

                    fig_monthly = charts_factory.create_line_chart(
                        monthly_df,
                        x='Month',
                        y='Events',
                        title="Monthly Event Patterns"
                    )
                    st.plotly_chart(fig_monthly, use_container_width=True)

            with col2:
                seasonal_data = temporal_data.get('seasonal_trends', {})
                if seasonal_data:
                    seasonal_df = pd.DataFrame(
                        list(seasonal_data.items()),
                        columns=['Quarter', 'Events']
                    )

                    fig_seasonal = charts_factory.create_bar_chart(
                        seasonal_df,
                        x='Quarter',
                        y='Events',
                        title="Seasonal Event Distribution"
                    )
                    st.plotly_chart(fig_seasonal, use_container_width=True)

            # Risk Analysis
            st.markdown("## ⚠️ Risk Analysis")

            risk_analytics = analytics.get('risk_analytics', {})
            risk_distribution = risk_analytics.get('risk_distribution', {})

            if risk_distribution:
                risk_df = pd.DataFrame(
                    list(risk_distribution.items()),
                    columns=['Risk Level', 'Count']
                )

                fig_risk = charts_factory.create_pie_chart(
                    risk_df,
                    values='Count',
                    names='Risk Level',
                    title="Risk Level Distribution"
                )
                st.plotly_chart(fig_risk, use_container_width=True)

            # High Risk Countries
            high_risk_countries = risk_analytics.get('high_risk_countries', [])
            if high_risk_countries:
                st.markdown("### 🚨 High Risk Countries")
                risk_table_df = pd.DataFrame(high_risk_countries)
                data_table.render_data_table(
                    risk_table_df,
                    title="Countries with Highest Risk Scores",
                    height=300
                )

        except Exception as e:
            logger.error(f"Analytics page rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load analytics. Please check data connectivity.",
                "Analytics Error"
            )


class DataExplorerPage:
    """Interactive Data Explorer Page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the data explorer page."""
        st.title("🔍 Data Explorer")
        st.markdown("Interactive exploration of climate event data.")

        try:
            # Load data
            data = data_service.load_climate_data()

            if data.empty:
                status_components.render_warning_message("No data available for exploration.")
                return

            # Data Overview
            st.markdown("## 📋 Data Overview")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Records", len(data))
            with col2:
                st.metric("Columns", len(data.columns))
            with col3:
                st.metric("Countries", data['country'].nunique() if 'country' in data.columns else 0)
            with col4:
                memory_mb = data.memory_usage(deep=True).sum() / 1024 / 1024
                st.metric("Memory Usage", f"{memory_mb:.1f} MB")

            # Interactive Filters
            st.markdown("## 🎯 Interactive Filters")

            filter_col1, filter_col2, filter_col3 = st.columns(3)

            with filter_col1:
                # Country filter
                if 'country' in data.columns:
                    countries = ['All'] + sorted(data['country'].unique().tolist())
                    selected_country = st.selectbox("Select Country:", countries)

            with filter_col2:
                # Event type filter
                if 'event_type' in data.columns:
                    event_types = ['All'] + sorted(data['event_type'].unique().tolist())
                    selected_event = st.selectbox("Select Event Type:", event_types)

            with filter_col3:
                # Year filter
                if 'year' in data.columns:
                    years = ['All'] + sorted(data['year'].dropna().unique().tolist(), reverse=True)
                    selected_year = st.selectbox("Select Year:", years)
                elif 'Year' in data.columns:
                    years = ['All'] + sorted(data['Year'].dropna().unique().tolist(), reverse=True)
                    selected_year = st.selectbox("Select Year:", years)

            # Apply filters
            filtered_data = data.copy()

            if 'selected_country' in locals() and selected_country != 'All':
                filtered_data = filtered_data[filtered_data['country'] == selected_country]

            if 'selected_event' in locals() and selected_event != 'All':
                filtered_data = filtered_data[filtered_data['event_type'] == selected_event]

            if 'selected_year' in locals() and selected_year != 'All':
                if 'year' in filtered_data.columns:
                    filtered_data = filtered_data[filtered_data['year'] == selected_year]
                elif 'Year' in filtered_data.columns:
                    filtered_data = filtered_data[filtered_data['Year'] == selected_year]

            # Display filtered data
            st.markdown(f"## 📊 Filtered Data ({len(filtered_data)} records)")

            if not filtered_data.empty:
                # Summary statistics
                st.markdown("### 📈 Summary Statistics")
                numeric_columns = filtered_data.select_dtypes(include=[np.number]).columns.tolist()

                if numeric_columns:
                    summary_stats = filtered_data[numeric_columns].describe()
                    data_table.render_data_table(
                        summary_stats.round(2),
                        title="Statistical Summary",
                        height=300
                    )

                # Data Table
                st.markdown("### 📋 Raw Data")

                # Column selector
                available_columns = filtered_data.columns.tolist()
                selected_columns = st.multiselect(
                    "Select columns to display:",
                    available_columns,
                    default=available_columns[:8] if len(available_columns) > 8 else available_columns
                )

                if selected_columns:
                    display_data = filtered_data[selected_columns]
                    data_table.render_data_table(
                        display_data,
                        title="Climate Events Data",
                        height=400
                    )

                # Download option
                if st.button("📥 Download Filtered Data"):
                    csv = filtered_data.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"climate_data_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )

                # Quick visualizations
                st.markdown("### 📊 Quick Visualizations")

                viz_col1, viz_col2 = st.columns(2)

                with viz_col1:
                    if 'event_type' in filtered_data.columns:
                        event_counts = filtered_data['event_type'].value_counts().reset_index()
                        event_counts.columns = ['Event Type', 'Count']

                        fig = charts_factory.create_bar_chart(
                            event_counts.head(10),
                            x='Event Type',
                            y='Count',
                            title="Event Types in Filtered Data"
                        )
                        st.plotly_chart(fig, use_container_width=True)

                with viz_col2:
                    if 'deaths' in filtered_data.columns and filtered_data['deaths'].sum() > 0:
                        fig_hist = charts_factory.create_histogram(
                            filtered_data[filtered_data['deaths'] > 0],
                            x='deaths',
                            title="Distribution of Casualties",
                            bins=20
                        )
                        st.plotly_chart(fig_hist, use_container_width=True)

            else:
                status_components.render_warning_message("No data matches the selected filters.")

        except Exception as e:
            logger.error(f"Data explorer page rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load data explorer. Please check data connectivity.",
                "Data Explorer Error"
            )


class ReportsPage:
    """Reports and Export Page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the reports page."""
        st.title("📄 Reports & Export")
        st.markdown("Generate comprehensive reports and export data for external analysis.")

        try:
            # Load analytics
            analytics = data_service.get_analytics()
            data_summary = data_service.get_data_summary()

            # Report Generation
            st.markdown("## 📊 Report Generation")

            report_type = st.selectbox(
                "Select Report Type:",
                [
                    "Executive Summary",
                    "Country Analysis",
                    "Risk Assessment",
                    "Temporal Analysis",
                    "Full Comprehensive Report"
                ]
            )

            if st.button("🔄 Generate Report"):
                with st.spinner(f"Generating {report_type}..."):
                    report_content = ReportsPage._generate_report(report_type, analytics, data_summary)

                st.markdown("### 📋 Generated Report")
                st.markdown(report_content)

                # Download option
                st.download_button(
                    label="📥 Download Report",
                    data=report_content,
                    file_name=f"{report_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )

            # Data Export
            st.markdown("## 💾 Data Export")

            export_format = st.selectbox(
                "Select Export Format:",
                ["CSV", "JSON", "Excel"]
            )

            export_scope = st.radio(
                "Export Scope:",
                ["Full Dataset", "Analytics Summary", "Country Statistics"]
            )

            if st.button("📤 Export Data"):
                try:
                    exported_data = ReportsPage._export_data(
                        data_service, export_scope, export_format
                    )

                    if exported_data:
                        st.download_button(
                            label=f"📥 Download {export_format}",
                            data=exported_data['data'],
                            file_name=exported_data['filename'],
                            mime=exported_data['mime_type']
                        )
                        status_components.render_success_message("Data export ready for download!")
                    else:
                        status_components.render_error_message("Failed to export data.")

                except Exception as e:
                    logger.error(f"Data export failed: {e}")
                    status_components.render_error_message(f"Export failed: {str(e)}")

            # Data Summary
            st.markdown("## 📈 Data Summary")
            summary_data = {
                'Total Records': data_summary.get('records', 0),
                'Data Quality Score': f"{data_summary.get('data_quality_score', 0):.1%}",
                'Countries': data_summary.get('countries', 0),
                'Event Types': data_summary.get('event_types', 0),
                'Date Range': f"{data_summary.get('date_range', ['N/A', 'N/A'])[0]} to {data_summary.get('date_range', ['N/A', 'N/A'])[1]}",
                'Memory Usage': f"{data_summary.get('memory_usage_mb', 0):.1f} MB",
                'Last Updated': data_summary.get('last_updated', 'Never')
            }

            data_table.render_summary_table(summary_data, "Dataset Summary")

        except Exception as e:
            logger.error(f"Reports page rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load reports page. Please check data connectivity.",
                "Reports Error"
            )

    @staticmethod
    def _generate_report(report_type: str, analytics: Dict[str, Any], data_summary: Dict[str, Any]) -> str:
        """Generate report content based on type."""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if report_type == "Executive Summary":
                return ReportsPage._generate_executive_summary(analytics, data_summary, timestamp)
            elif report_type == "Country Analysis":
                return ReportsPage._generate_country_analysis(analytics, timestamp)
            elif report_type == "Risk Assessment":
                return ReportsPage._generate_risk_assessment(analytics, timestamp)
            elif report_type == "Temporal Analysis":
                return ReportsPage._generate_temporal_analysis(analytics, timestamp)
            else:
                return ReportsPage._generate_comprehensive_report(analytics, data_summary, timestamp)

        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return f"# Report Generation Error\n\nFailed to generate {report_type}: {str(e)}"

    @staticmethod
    def _generate_executive_summary(analytics: Dict[str, Any], data_summary: Dict[str, Any], timestamp: str) -> str:
        """Generate executive summary report."""
        global_overview = analytics.get('global_overview', {})

        return f"""# Executive Summary - Climate Intelligence Report

**Generated:** {timestamp}

## Key Metrics

- **Total Events Analyzed:** {global_overview.get('total_events', 0):,}
- **Countries Affected:** {global_overview.get('total_countries', 0):,}
- **Total Casualties:** {global_overview.get('total_deaths', 0):,}
- **Economic Impact:** ${global_overview.get('total_damage', 0)/1e9:.2f} Billion USD
- **Data Quality Score:** {data_summary.get('data_quality_score', 0):.1%}

## Strategic Insights

- **Most Affected Region:** {global_overview.get('most_affected_country', 'Unknown')}
- **Deadliest Event Type:** {global_overview.get('deadliest_event_type', 'Unknown')}
- **Analysis Period:** {data_summary.get('date_range', ['N/A', 'N/A'])[0]} to {data_summary.get('date_range', ['N/A', 'N/A'])[1]}

## Recommendations

1. Focus risk mitigation efforts on high-impact regions
2. Develop targeted strategies for the most frequent event types
3. Enhance monitoring systems for early warning capabilities
4. Invest in resilient infrastructure in vulnerable areas

---
*Report generated by Climate Intelligence Platform v3.0*
"""

    @staticmethod
    def _generate_country_analysis(analytics: Dict[str, Any], timestamp: str) -> str:
        """Generate country analysis report."""
        country_stats = analytics.get('country_statistics', [])[:10]  # Top 10

        report = f"""# Country Analysis Report

**Generated:** {timestamp}

## Top 10 Most Affected Countries

"""

        for i, country in enumerate(country_stats, 1):
            report += f"""### {i}. {country.get('country', 'Unknown')}
- **Total Events:** {country.get('total_events', 0):,}
- **Casualties:** {country.get('total_deaths', 0):,}
- **Economic Damage:** ${country.get('total_damage', 0)/1e6:.1f}M USD
- **Risk Score:** {country.get('risk_score', 0):.2f}
- **Primary Event Type:** {country.get('dominant_event_type', 'Unknown')}

"""

        return report

    @staticmethod
    def _generate_risk_assessment(analytics: Dict[str, Any], timestamp: str) -> str:
        """Generate risk assessment report."""
        risk_analytics = analytics.get('risk_analytics', {})

        return f"""# Risk Assessment Report

**Generated:** {timestamp}

## Risk Distribution Analysis

{risk_analytics.get('risk_distribution', {})}

## High-Risk Countries

Top countries requiring immediate attention:

"""

    @staticmethod
    def _generate_temporal_analysis(analytics: Dict[str, Any], timestamp: str) -> str:
        """Generate temporal analysis report."""
        temporal_trends = analytics.get('temporal_trends', {})

        return f"""# Temporal Analysis Report

**Generated:** {timestamp}

## Event Frequency Trends

Analysis of climate event patterns over time.

### Yearly Trends
{temporal_trends.get('yearly_trends', {})}

### Monthly Patterns
{temporal_trends.get('monthly_patterns', {})}

### Seasonal Distribution
{temporal_trends.get('seasonal_trends', {})}

## Key Findings

- Temporal patterns reveal seasonal vulnerabilities
- Multi-year trends indicate climate change impacts
- Event clustering suggests regional risk factors

---
*Analysis based on historical climate event data*
"""

    @staticmethod
    def _generate_comprehensive_report(analytics: Dict[str, Any], data_summary: Dict[str, Any], timestamp: str) -> str:
        """Generate comprehensive report."""
        exec_summary = ReportsPage._generate_executive_summary(analytics, data_summary, timestamp)
        country_analysis = ReportsPage._generate_country_analysis(analytics, timestamp)
        risk_assessment = ReportsPage._generate_risk_assessment(analytics, timestamp)
        temporal_analysis = ReportsPage._generate_temporal_analysis(analytics, timestamp)

        return f"""{exec_summary}

{country_analysis}

{risk_assessment}

{temporal_analysis}

## Methodology

This comprehensive analysis is based on:
- Historical climate event data
- Statistical modeling and trend analysis
- Risk assessment algorithms
- Geographic and temporal clustering

## Data Quality Assessment

- **Completeness:** {data_summary.get('data_quality_score', 0):.1%}
- **Coverage:** {data_summary.get('records', 0):,} events across {data_summary.get('countries', 0)} countries
- **Temporal Span:** {data_summary.get('date_range', ['N/A', 'N/A'])[0]} to {data_summary.get('date_range', ['N/A', 'N/A'])[1]}

---
*Comprehensive report generated by Climate Intelligence Platform v3.0*
"""

    @staticmethod
    def _export_data(data_service: DataService, export_scope: str, export_format: str) -> Optional[Dict[str, Any]]:
        """Export data in specified format."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            if export_scope == "Full Dataset":
                data = data_service.load_climate_data()
                base_filename = f"climate_data_full_{timestamp}"
            elif export_scope == "Analytics Summary":
                analytics = data_service.get_analytics()
                data = pd.DataFrame([analytics.get('global_overview', {})])
                base_filename = f"climate_analytics_{timestamp}"
            else:  # Country Statistics
                analytics = data_service.get_analytics()
                country_stats = analytics.get('country_statistics', [])
                data = pd.DataFrame(country_stats)
                base_filename = f"country_statistics_{timestamp}"

            if export_format == "CSV":
                csv_data = data.to_csv(index=False)
                return {
                    'data': csv_data,
                    'filename': f"{base_filename}.csv",
                    'mime_type': "text/csv"
                }
            elif export_format == "JSON":
                json_data = data.to_json(orient='records', indent=2)
                return {
                    'data': json_data,
                    'filename': f"{base_filename}.json",
                    'mime_type': "application/json"
                }
            elif export_format == "Excel":
                # For Excel, we need to use BytesIO
                import io
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    data.to_excel(writer, index=False, sheet_name='Climate Data')
                excel_data = excel_buffer.getvalue()
                return {
                    'data': excel_data,
                    'filename': f"{base_filename}.xlsx",
                    'mime_type': "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                }

        except Exception as e:
            logger.error(f"Data export failed: {e}")
            return None


class GeographicMapsPage:
    """Geographic visualization and spatial analysis page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the geographic maps page."""
        st.title("🗺️ Geographic Intelligence Maps")
        st.markdown("Advanced geospatial analysis and visualization of climate events.")

        try:
            # Load data
            data = data_service.load_climate_data()

            if data.empty:
                status_components.render_warning_message("No data available for geographic analysis.")
                return

            # Check for geographic data
            if 'latitude' not in data.columns or 'longitude' not in data.columns:
                status_components.render_error_message("Geographic coordinates (latitude/longitude) not available in dataset.")
                return

            # Filter out invalid coordinates
            geo_data = data.dropna(subset=['latitude', 'longitude'])

            if geo_data.empty:
                status_components.render_warning_message("No valid geographic coordinates available.")
                return

            # Geographic Overview
            st.markdown("## 🌍 Geographic Overview")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Events with Coordinates", f"{len(geo_data):,}")
            with col2:
                st.metric("Countries with Data", geo_data['country'].nunique())
            with col3:
                coverage_pct = (len(geo_data) / len(data)) * 100
                st.metric("Geographic Coverage", f"{coverage_pct:.1f}%")

            # Map Controls
            st.markdown("## 📊 Interactive Maps")

            map_tab1, map_tab2, map_tab3 = st.tabs(["Event Distribution", "Density Analysis", "Impact Mapping"])

            with map_tab1:
                st.markdown("### 📍 Event Distribution Map")

                # Filters for event map
                col1, col2 = st.columns(2)
                with col1:
                    selected_event_types = st.multiselect(
                        "Filter by Event Type:",
                        options=geo_data['event_type'].unique(),
                        default=[],
                        key="geo_event_filter"
                    )

                with col2:
                    impact_threshold = st.slider(
                        "Minimum Economic Impact (Million USD):",
                        min_value=0.0,
                        max_value=float(geo_data.get('economic_impact_million_usd', pd.Series([1000])).max()),
                        value=0.0,
                        key="geo_impact_filter"
                    )

                # Apply filters
                filtered_geo_data = geo_data.copy()
                if selected_event_types:
                    filtered_geo_data = filtered_geo_data[filtered_geo_data['event_type'].isin(selected_event_types)]

                if 'economic_impact_million_usd' in filtered_geo_data.columns:
                    filtered_geo_data = filtered_geo_data[filtered_geo_data['economic_impact_million_usd'] >= impact_threshold]

                if not filtered_geo_data.empty:
                    # Create event distribution map
                    fig_events = charts_factory.create_geo_map(
                        filtered_geo_data,
                        lat_col='latitude',
                        lon_col='longitude',
                        color_col='event_type',
                        size_col='economic_impact_million_usd' if 'economic_impact_million_usd' in filtered_geo_data.columns else None,
                        title="Climate Events Geographic Distribution"
                    )
                    st.plotly_chart(fig_events, use_container_width=True)

                    # Event summary table
                    st.markdown("### 📋 Filtered Events Summary")
                    event_summary = filtered_geo_data.groupby(['country', 'event_type']).agg({
                        'event_id': 'count',
                        'deaths': 'sum',
                        'economic_impact_million_usd': 'sum' if 'economic_impact_million_usd' in filtered_geo_data.columns else lambda x: 0
                    }).reset_index()
                    event_summary.columns = ['Country', 'Event Type', 'Count', 'Total Deaths', 'Total Damage (M USD)']

                    data_table.render_data_table(
                        event_summary.head(20),
                        title="Top Events by Location",
                        height=300
                    )
                else:
                    status_components.render_warning_message("No events match the selected filters.")

            with map_tab2:
                st.markdown("### 🔥 Event Density Analysis")

                # Create density heatmap
                fig_density = charts_factory.create_density_map(
                    geo_data,
                    lat_col='latitude',
                    lon_col='longitude',
                    title="Climate Event Density Heatmap"
                )
                st.plotly_chart(fig_density, use_container_width=True)

                # Density statistics
                st.markdown("### 📈 Density Insights")

                # Calculate density metrics (simplified approach)
                lat_bins = pd.cut(geo_data['latitude'], bins=20)
                lon_bins = pd.cut(geo_data['longitude'], bins=20)
                density_grid = geo_data.groupby([lat_bins, lon_bins]).size().reset_index(name='event_count')

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Highest Concentration", f"{density_grid['event_count'].max()} events")
                with col2:
                    st.metric("Average Density", f"{density_grid['event_count'].mean():.1f} events per grid")

                # Hot spots identification
                st.markdown("### 🔥 Climate Event Hotspots")
                hotspots = geo_data.groupby('country').agg({
                    'event_id': 'count',
                    'latitude': 'mean',
                    'longitude': 'mean',
                    'deaths': 'sum',
                    'economic_impact_million_usd': 'sum' if 'economic_impact_million_usd' in geo_data.columns else lambda x: 0
                }).reset_index()
                hotspots = hotspots.sort_values('event_id', ascending=False).head(10)
                hotspots.columns = ['Country', 'Event Count', 'Avg Latitude', 'Avg Longitude', 'Total Deaths', 'Total Damage (M USD)']

                data_table.render_data_table(hotspots, title="Top 10 Climate Hotspots", height=300)

            with map_tab3:
                st.markdown("### 💥 Economic Impact Mapping")

                if 'economic_impact_million_usd' not in geo_data.columns:
                    status_components.render_warning_message("Economic impact data not available for mapping.")
                else:
                    # Impact visualization controls
                    impact_metric = st.selectbox(
                        "Select Impact Metric:",
                        options=['economic_impact_million_usd', 'deaths', 'affected_population'],
                        format_func=lambda x: {
                            'economic_impact_million_usd': 'Economic Impact (Million USD)',
                            'deaths': 'Death Toll',
                            'affected_population': 'Affected Population'
                        }.get(x, x),
                        key="impact_metric_select"
                    )

                    if impact_metric in geo_data.columns:
                        # Create impact map
                        impact_data = geo_data[geo_data[impact_metric] > 0]

                        if not impact_data.empty:
                            fig_impact = charts_factory.create_geo_map(
                                impact_data,
                                lat_col='latitude',
                                lon_col='longitude',
                                color_col=impact_metric,
                                size_col=impact_metric,
                                title=f"Climate Events by {impact_metric.replace('_', ' ').title()}"
                            )
                            st.plotly_chart(fig_impact, use_container_width=True)

                            # Impact statistics
                            st.markdown("### 📊 Impact Analysis")

                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Total Impact", f"{impact_data[impact_metric].sum():,.0f}")
                            with col2:
                                st.metric("Average Impact", f"{impact_data[impact_metric].mean():,.0f}")
                            with col3:
                                st.metric("Highest Single Impact", f"{impact_data[impact_metric].max():,.0f}")

                            # Top impact events
                            st.markdown("### 🎯 Highest Impact Events")
                            top_impact = impact_data.nlargest(10, impact_metric)[
                                ['country', 'event_type', 'date', impact_metric, 'latitude', 'longitude']
                            ].copy()
                            top_impact['date'] = pd.to_datetime(top_impact['date']).dt.strftime('%Y-%m-%d')

                            data_table.render_data_table(
                                top_impact,
                                title=f"Top 10 Events by {impact_metric.replace('_', ' ').title()}",
                                height=300
                            )
                        else:
                            status_components.render_warning_message(f"No events with {impact_metric} data available.")

            # Regional Analysis
            st.markdown("## 🌎 Regional Geographic Analysis")

            # Group by regions if available, otherwise by continent approximation
            if 'region' in geo_data.columns:
                regional_summary = geo_data.groupby('region').agg({
                    'event_id': 'count',
                    'country': 'nunique',
                    'deaths': 'sum',
                    'economic_impact_million_usd': 'sum' if 'economic_impact_million_usd' in geo_data.columns else lambda x: 0,
                    'latitude': 'mean',
                    'longitude': 'mean'
                }).reset_index()
                regional_summary.columns = ['Region', 'Events', 'Countries', 'Deaths', 'Economic Impact (M USD)', 'Center Lat', 'Center Lon']
            else:
                # Simple continent approximation based on coordinates
                def get_continent(lat, lon):
                    if lat > 35 and lon > -10 and lon < 60:
                        return "Europe"
                    elif lat > 10 and lon > 60 and lon < 140:
                        return "Asia"
                    elif lat > -35 and lat < 35 and lon > -20 and lon < 50:
                        return "Africa"
                    elif lon > -170 and lon < -30:
                        return "Americas"
                    elif lat < -10 and lon > 110:
                        return "Oceania"
                    else:
                        return "Other"

                geo_data['continent'] = geo_data.apply(lambda row: get_continent(row['latitude'], row['longitude']), axis=1)
                regional_summary = geo_data.groupby('continent').agg({
                    'event_id': 'count',
                    'country': 'nunique',
                    'deaths': 'sum',
                    'economic_impact_million_usd': 'sum' if 'economic_impact_million_usd' in geo_data.columns else lambda x: 0,
                    'latitude': 'mean',
                    'longitude': 'mean'
                }).reset_index()
                regional_summary.columns = ['Continent', 'Events', 'Countries', 'Deaths', 'Economic Impact (M USD)', 'Center Lat', 'Center Lon']

            # Regional summary chart
            if len(regional_summary) > 1:
                fig_regional = charts_factory.create_bar_chart(
                    regional_summary,
                    x=regional_summary.columns[0],  # Region or Continent
                    y='Events',
                    title="Climate Events by Geographic Region",
                    color='Events'
                )
                st.plotly_chart(fig_regional, use_container_width=True)

                # Regional summary table
                data_table.render_data_table(
                    regional_summary,
                    title="Regional Summary Statistics",
                    height=300
                )

        except Exception as e:
            logger.error(f"Geographic maps page rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load geographic analysis. Please check data connectivity.",
                "Geographic Analysis Error"
            )


class ClusterAnalysisPage:
    """Advanced cluster analysis and pattern recognition page."""

    @staticmethod
    def render(data_service: DataService) -> None:
        """Render the cluster analysis page."""
        st.title("🔬 Cluster Analysis & Pattern Recognition")
        st.markdown("Advanced machine learning-powered clustering analysis of climate events.")

        try:
            # Load data
            data = data_service.load_climate_data()

            if data.empty:
                status_components.render_warning_message("No data available for cluster analysis.")
                return

            # Initialize cluster service
            cluster_service = ClusterService()

            # Cluster Analysis Controls
            st.markdown("## ⚙️ Analysis Configuration")

            analysis_type = st.selectbox(
                "Select Analysis Type:",
                options=['Geographic Clustering', 'Impact Clustering', 'Temporal Clustering', 'PCA Analysis'],
                key="cluster_analysis_type"
            )

            if analysis_type == 'Geographic Clustering':
                ClusterAnalysisPage._render_geographic_clustering(data, cluster_service)

            elif analysis_type == 'Impact Clustering':
                ClusterAnalysisPage._render_impact_clustering(data, cluster_service)

            elif analysis_type == 'Temporal Clustering':
                ClusterAnalysisPage._render_temporal_clustering(data, cluster_service)

            elif analysis_type == 'PCA Analysis':
                ClusterAnalysisPage._render_pca_analysis(data, cluster_service)

        except Exception as e:
            logger.error(f"Cluster analysis page rendering failed: {e}")
            status_components.render_error_message(
                "Failed to load cluster analysis. Please check data connectivity.",
                "Cluster Analysis Error"
            )

    @staticmethod
    def _render_geographic_clustering(data: pd.DataFrame, cluster_service: ClusterService) -> None:
        """Render geographic clustering analysis."""
        st.markdown("### 🗺️ Geographic Clustering Analysis")
        st.markdown("Identify spatial patterns and geographic clusters of climate events.")

        # Check for geographic data
        if 'latitude' not in data.columns or 'longitude' not in data.columns:
            status_components.render_error_message("Geographic coordinates not available for clustering.")
            return

        col1, col2 = st.columns(2)
        with col1:
            n_clusters = st.slider("Number of Clusters:", min_value=2, max_value=10, value=5, key="geo_clusters")
        with col2:
            algorithm = st.selectbox("Algorithm:", options=['kmeans', 'dbscan', 'hierarchical'], key="geo_algorithm")

        if st.button("🔄 Perform Geographic Clustering"):
            with st.spinner("Analyzing geographic patterns..."):
                results = cluster_service.perform_geographic_clustering(data, n_clusters, algorithm)

                if 'error' in results:
                    status_components.render_error_message(results['error'])
                else:
                    clustered_data = results['clustered_data']

                    # Cluster quality metrics
                    st.markdown("#### 📊 Clustering Quality Metrics")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Number of Clusters", results['n_clusters'])
                    with col2:
                        st.metric("Silhouette Score", f"{results['silhouette_score']:.3f}")
                    with col3:
                        st.metric("Calinski-Harabasz Score", f"{results['calinski_harabasz_score']:.1f}")

                    # Visualize clusters on map
                    if 'latitude' in clustered_data.columns and 'longitude' in clustered_data.columns:
                        fig_cluster_map = charts_factory.create_geo_map(
                            clustered_data,
                            lat_col='latitude',
                            lon_col='longitude',
                            color_col='geo_cluster',
                            title="Geographic Clusters of Climate Events"
                        )
                        st.plotly_chart(fig_cluster_map, use_container_width=True)

                    # Cluster statistics
                    st.markdown("#### 📈 Cluster Statistics")
                    cluster_stats = results.get('cluster_stats', {})

                    if cluster_stats:
                        cluster_summary = []
                        for cluster_name, stats in cluster_stats.items():
                            cluster_summary.append({
                                'Cluster': cluster_name,
                                'Size': stats['size'],
                                'Center Lat': f"{stats['center_lat']:.3f}",
                                'Center Lon': f"{stats['center_lon']:.3f}",
                                'Geographic Span': f"{stats['lat_range']:.2f}° × {stats['lon_range']:.2f}°",
                                'Total Impact (M USD)': f"{stats['total_impact']:.1f}"
                            })

                        cluster_summary_df = pd.DataFrame(cluster_summary)
                        data_table.render_data_table(cluster_summary_df, title="Geographic Cluster Summary")

                    # Recommendations
                    recommendations = cluster_service.get_cluster_recommendations(results, 'geographic')
                    if recommendations:
                        st.markdown("#### 💡 Strategic Recommendations")
                        for i, rec in enumerate(recommendations, 1):
                            st.markdown(f"{i}. {rec}")

    @staticmethod
    def _render_impact_clustering(data: pd.DataFrame, cluster_service: ClusterService) -> None:
        """Render impact clustering analysis."""
        st.markdown("### 💥 Impact-Based Clustering Analysis")
        st.markdown("Group events by their economic, social, and human impact patterns.")

        # Feature selection for impact clustering
        available_features = ['deaths', 'affected_population', 'economic_impact_million_usd', 'duration_days']
        available_features = [f for f in available_features if f in data.columns]

        if not available_features:
            status_components.render_error_message("No impact features available for clustering.")
            return

        selected_features = st.multiselect(
            "Select Impact Features:",
            options=available_features,
            default=available_features[:3],
            key="impact_features"
        )

        if not selected_features:
            status_components.render_warning_message("Please select at least one impact feature.")
            return

        col1, col2 = st.columns(2)
        with col1:
            n_clusters = st.slider("Number of Impact Clusters:", min_value=2, max_value=8, value=4, key="impact_clusters")
        with col2:
            algorithm = st.selectbox("Algorithm:", options=['kmeans', 'hierarchical'], key="impact_algorithm")

        if st.button("🔄 Perform Impact Clustering"):
            with st.spinner("Analyzing impact patterns..."):
                results = cluster_service.perform_impact_clustering(data, selected_features, n_clusters, algorithm)

                if 'error' in results:
                    status_components.render_error_message(results['error'])
                else:
                    clustered_data = results['clustered_data']

                    # Cluster quality metrics
                    st.markdown("#### 📊 Clustering Quality Metrics")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Impact Clusters", results['n_clusters'])
                    with col2:
                        st.metric("Silhouette Score", f"{results['silhouette_score']:.3f}")
                    with col3:
                        st.metric("Features Used", len(results['features_used']))

                    # Visualize clusters
                    if len(selected_features) >= 2:
                        fig_impact_scatter = charts_factory.create_cluster_scatter(
                            clustered_data,
                            x=selected_features[0],
                            y=selected_features[1],
                            cluster_col='impact_cluster',
                            title=f"Impact Clusters: {selected_features[0]} vs {selected_features[1]}"
                        )
                        st.plotly_chart(fig_impact_scatter, use_container_width=True)

                        # 3D visualization if 3+ features
                        if len(selected_features) >= 3:
                            fig_3d_impact = charts_factory.create_3d_cluster_plot(
                                clustered_data,
                                x=selected_features[0],
                                y=selected_features[1],
                                z=selected_features[2],
                                cluster_col='impact_cluster',
                                title="3D Impact Cluster Visualization"
                            )
                            st.plotly_chart(fig_3d_impact, use_container_width=True)

                    # Impact cluster analysis
                    st.markdown("#### 📈 Impact Cluster Profiles")
                    cluster_stats = results.get('cluster_stats', {})

                    if cluster_stats:
                        for cluster_name, stats in cluster_stats.items():
                            with st.expander(f"📋 {cluster_name} Analysis (Size: {stats['size']} events)"):

                                # Feature statistics
                                st.markdown("**Average Impact Metrics:**")
                                feature_stats = stats.get('avg_features', {})

                                for feature, values in feature_stats.items():
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric(f"{feature.replace('_', ' ').title()} (Mean)", f"{values['mean']:.1f}")
                                    with col2:
                                        st.metric(f"{feature.replace('_', ' ').title()} (Max)", f"{values['max']:.1f}")
                                    with col3:
                                        st.metric(f"{feature.replace('_', ' ').title()} (Std)", f"{values['std']:.1f}")

                                # Geographic and event distribution
                                st.markdown("**Event Composition:**")
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.markdown("Top Countries:")
                                    for country, count in stats.get('top_countries', {}).items():
                                        st.markdown(f"- {country}: {count} events")

                                with col2:
                                    st.markdown("Top Event Types:")
                                    for event_type, count in stats.get('top_event_types', {}).items():
                                        st.markdown(f"- {event_type}: {count} events")

                    # Recommendations
                    recommendations = cluster_service.get_cluster_recommendations(results, 'impact')
                    if recommendations:
                        st.markdown("#### 💡 Strategic Recommendations")
                        for i, rec in enumerate(recommendations, 1):
                            st.markdown(f"{i}. {rec}")

    @staticmethod
    def _render_temporal_clustering(data: pd.DataFrame, cluster_service: ClusterService) -> None:
        """Render temporal clustering analysis."""
        st.markdown("### ⏰ Temporal Pattern Clustering")
        st.markdown("Discover seasonal, cyclical, and temporal patterns in climate events.")

        # Available temporal features
        temporal_features = ['year', 'month', 'duration_days']
        temporal_features = [f for f in temporal_features if f in data.columns]

        if not temporal_features:
            status_components.render_error_message("No temporal features available for clustering.")
            return

        selected_temporal_features = st.multiselect(
            "Select Temporal Features:",
            options=temporal_features + ['seasonal_cycle', 'yearly_trend'],
            default=temporal_features[:2],
            key="temporal_features"
        )

        n_clusters = st.slider("Number of Temporal Clusters:", min_value=2, max_value=6, value=4, key="temporal_clusters")

        if st.button("🔄 Perform Temporal Clustering"):
            with st.spinner("Analyzing temporal patterns..."):
                results = cluster_service.perform_temporal_clustering(data, selected_temporal_features, n_clusters)

                if 'error' in results:
                    status_components.render_error_message(results['error'])
                else:
                    clustered_data = results['clustered_data']

                    # Quality metrics
                    st.markdown("#### 📊 Temporal Clustering Quality")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Temporal Clusters", results['n_clusters'])
                    with col2:
                        st.metric("Silhouette Score", f"{results['silhouette_score']:.3f}")
                    with col3:
                        st.metric("Features Used", len(results['features_used']))

                    # Temporal visualizations
                    if 'month' in clustered_data.columns and 'year' in clustered_data.columns:
                        # Monthly pattern by cluster
                        monthly_cluster = clustered_data.groupby(['temporal_cluster', 'month']).size().reset_index(name='event_count')
                        fig_temporal = charts_factory.create_line_chart(
                            monthly_cluster,
                            x='month',
                            y='event_count',
                            color='temporal_cluster',
                            title="Monthly Event Patterns by Temporal Cluster"
                        )
                        st.plotly_chart(fig_temporal, use_container_width=True)

                        # Yearly trends by cluster
                        yearly_cluster = clustered_data.groupby(['temporal_cluster', 'year']).size().reset_index(name='event_count')
                        fig_yearly = charts_factory.create_line_chart(
                            yearly_cluster,
                            x='year',
                            y='event_count',
                            color='temporal_cluster',
                            title="Yearly Event Trends by Temporal Cluster"
                        )
                        st.plotly_chart(fig_yearly, use_container_width=True)

                    # Cluster statistics
                    st.markdown("#### 📈 Temporal Cluster Profiles")
                    cluster_stats = results.get('cluster_stats', {})

                    if cluster_stats:
                        for cluster_name, stats in cluster_stats.items():
                            with st.expander(f"⏰ {cluster_name} Analysis (Size: {stats['size']} events)"):

                                # Temporal characteristics
                                st.markdown("**Temporal Characteristics:**")
                                temporal_features = stats.get('temporal_features', {})

                                for feature, values in temporal_features.items():
                                    if isinstance(values, dict) and 'mean' in values:
                                        col1, col2 = st.columns(2)
                                        with col1:
                                            st.metric(f"Avg {feature.replace('_', ' ').title()}", f"{values['mean']:.1f}")
                                        with col2:
                                            range_str = f"{values['range'][0]:.1f} - {values['range'][1]:.1f}"
                                            st.metric(f"{feature.replace('_', ' ').title()} Range", range_str)

                                # Seasonal patterns
                                if 'seasonal_distribution' in stats:
                                    st.markdown("**Seasonal Distribution:**")
                                    seasonal_data = stats['seasonal_distribution']
                                    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                                             'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

                                    seasonal_df = pd.DataFrame([
                                        {'Month': months[month-1], 'Events': count}
                                        for month, count in seasonal_data.items()
                                    ])

                                    if not seasonal_df.empty:
                                        fig_seasonal = charts_factory.create_bar_chart(
                                            seasonal_df,
                                            x='Month',
                                            y='Events',
                                            title=f"Seasonal Pattern - {cluster_name}"
                                        )
                                        st.plotly_chart(fig_seasonal, use_container_width=True)

                    # Recommendations
                    recommendations = cluster_service.get_cluster_recommendations(results, 'temporal')
                    if recommendations:
                        st.markdown("#### 💡 Strategic Recommendations")
                        for i, rec in enumerate(recommendations, 1):
                            st.markdown(f"{i}. {rec}")

    @staticmethod
    def _render_pca_analysis(data: pd.DataFrame, cluster_service: ClusterService) -> None:
        """Render PCA analysis."""
        st.markdown("### 🔍 Principal Component Analysis (PCA)")
        st.markdown("Dimensionality reduction and feature importance analysis.")

        # Feature selection for PCA
        numeric_features = data.select_dtypes(include=[np.number]).columns.tolist()
        # Remove ID and encoding columns
        numeric_features = [f for f in numeric_features if not f.endswith('_encoding') and f != 'event_id']

        if len(numeric_features) < 2:
            status_components.render_error_message("Insufficient numeric features for PCA analysis.")
            return

        selected_features = st.multiselect(
            "Select Features for PCA:",
            options=numeric_features,
            default=numeric_features[:5],
            key="pca_features"
        )

        if len(selected_features) < 2:
            status_components.render_warning_message("Please select at least 2 features for PCA.")
            return

        n_components = st.slider("Number of Components:", min_value=2, max_value=min(len(selected_features), 5), value=3, key="pca_components")

        if st.button("🔄 Perform PCA Analysis"):
            with st.spinner("Performing PCA analysis..."):
                results = cluster_service.perform_pca_analysis(data, selected_features, n_components)

                if 'error' in results:
                    status_components.render_error_message(results['error'])
                else:
                    pca_data = results['pca_data']
                    explained_variance = results['explained_variance_ratio']
                    cumulative_variance = results['cumulative_variance']

                    # PCA Results
                    st.markdown("#### 📊 PCA Results")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Components", n_components)
                    with col2:
                        st.metric("Total Variance Explained", f"{cumulative_variance[-1]:.1%}")
                    with col3:
                        st.metric("Features Analyzed", len(selected_features))

                    # Explained variance chart
                    variance_df = pd.DataFrame({
                        'Component': [f'PC{i+1}' for i in range(n_components)],
                        'Explained Variance': explained_variance,
                        'Cumulative Variance': cumulative_variance
                    })

                    fig_variance = charts_factory.create_bar_chart(
                        variance_df,
                        x='Component',
                        y='Explained Variance',
                        title="Principal Components - Explained Variance"
                    )
                    st.plotly_chart(fig_variance, use_container_width=True)

                    # PCA scatter plots
                    if n_components >= 2:
                        # 2D PCA plot
                        fig_pca_2d = charts_factory.create_scatter_plot(
                            pca_data,
                            x='PC1',
                            y='PC2',
                            color='event_type' if 'event_type' in pca_data.columns else None,
                            title="PCA Visualization - First Two Components"
                        )
                        st.plotly_chart(fig_pca_2d, use_container_width=True)

                        # 3D PCA plot if available
                        if n_components >= 3:
                            fig_pca_3d = charts_factory.create_3d_cluster_plot(
                                pca_data,
                                x='PC1',
                                y='PC2',
                                z='PC3',
                                cluster_col='event_type' if 'event_type' in pca_data.columns else 'country',
                                title="3D PCA Visualization"
                            )
                            st.plotly_chart(fig_pca_3d, use_container_width=True)

                    # Feature importance (component loadings)
                    st.markdown("#### 🎯 Feature Importance Analysis")

                    components_matrix = np.array(results['components'])
                    feature_importance = []

                    for i in range(n_components):
                        for j, feature in enumerate(selected_features):
                            feature_importance.append({
                                'Component': f'PC{i+1}',
                                'Feature': feature.replace('_', ' ').title(),
                                'Loading': abs(components_matrix[i, j]),
                                'Loading_Raw': components_matrix[i, j]
                            })

                    importance_df = pd.DataFrame(feature_importance)
                    importance_df = importance_df.sort_values(['Component', 'Loading'], ascending=[True, False])

                    # Top loadings for each component
                    for i in range(n_components):
                        component_data = importance_df[importance_df['Component'] == f'PC{i+1}'].head(5)

                        with st.expander(f"📋 PC{i+1} - Top Feature Contributions (Variance: {explained_variance[i]:.1%})"):
                            fig_loadings = charts_factory.create_bar_chart(
                                component_data,
                                x='Feature',
                                y='Loading',
                                title=f"Feature Loadings for PC{i+1}"
                            )
                            st.plotly_chart(fig_loadings, use_container_width=True)