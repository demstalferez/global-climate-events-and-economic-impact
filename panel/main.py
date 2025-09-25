"""
Climate Intelligence Platform - Main Application
===============================================

Professional Streamlit application for climate event analysis and risk intelligence.
Built with modern Python practices, modular architecture, and enterprise-grade components.

Features:
- Executive dashboard with real-time KPIs
- Advanced analytics and statistical modeling
- Interactive data exploration
- Professional reporting and export capabilities
- Comprehensive error handling and logging

Author: Climate Intelligence Team
Version: 3.0.0 Professional Edition
"""

import streamlit as st
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Core imports
from src.core.config import get_config, init_config
from src.core.logging import setup_logging, get_logger
from src.core.exceptions import ClimateIntelligenceError
from src.services.data_service import DataService
from src.ui.pages import HomePage, AnalyticsPage, DataExplorerPage, ReportsPage, GeographicMapsPage, ClusterAnalysisPage
from src.ui.components import status_components

# Initialize application
logger = get_logger(__name__)


class ClimateIntelligenceApp:
    """
    Main application class for the Climate Intelligence Platform.

    Manages application lifecycle, navigation, and component orchestration
    with professional error handling and state management.
    """

    def __init__(self):
        """Initialize the application with configuration and services."""
        try:
            # Initialize configuration
            self.config = init_config()

            # Setup logging
            setup_logging(self.config)

            # Initialize services
            self.data_service = DataService(self.config)

            # Application state
            self.pages = {
                "Home": {"component": HomePage, "icon": "🏠"},
                "Analytics": {"component": AnalyticsPage, "icon": "📊"},
                "Geographic Maps": {"component": GeographicMapsPage, "icon": "🗺️"},
                "Cluster Analysis": {"component": ClusterAnalysisPage, "icon": "🔬"},
                "Data Explorer": {"component": DataExplorerPage, "icon": "🔍"},
                "Reports": {"component": ReportsPage, "icon": "📄"}
            }

            logger.info("Climate Intelligence Platform initialized successfully")

        except Exception as e:
            logger.error(f"Application initialization failed: {e}")
            st.error(f"❌ **Initialization Error:** {e}")
            st.stop()

    def configure_page(self) -> None:
        """Configure Streamlit page settings."""
        app_config = self.config.get_app_config()

        st.set_page_config(
            page_title=app_config.page_title,
            page_icon=app_config.page_icon,
            layout=app_config.layout,
            initial_sidebar_state=app_config.sidebar_state,
            menu_items={
                'Get Help': 'https://github.com/climate-intelligence/support',
                'Report a bug': 'https://github.com/climate-intelligence/issues',
                'About': f"# {app_config.name} v{app_config.version}\n\n"
                         "Professional climate event analysis and risk intelligence platform."
            }
        )

    def render_sidebar(self) -> str:
        """
        Render the application sidebar with navigation and system status.

        Returns:
            Selected page name
        """
        with st.sidebar:
            # Application header
            st.markdown(f"""
            # 🌍 Climate Intelligence
            **Professional Edition v{self.config.get('app.version', '3.0.0')}**

            Real-time climate risk intelligence platform for strategic decision-making.
            """)

            st.markdown("---")

            # Navigation
            st.markdown("## 🧭 Navigation")

            # Page selection
            page_names = list(self.pages.keys())
            page_icons = [self.pages[name]["icon"] for name in page_names]

            selected_page = st.radio(
                "Navigate to:",
                page_names,
                format_func=lambda x: f"{self.pages[x]['icon']} {x}",
                key="page_navigation"
            )

            st.markdown("---")

            # System Status
            self._render_sidebar_status()

            # Data Management
            st.markdown("## 🔄 Data Management")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 Refresh", help="Refresh data from source"):
                    self._refresh_data()

            with col2:
                if st.button("ℹ️ Info", help="Show data information"):
                    self._show_data_info()

            # Footer
            st.markdown("---")
            st.markdown("""
            <div style='text-align: center; color: #666; font-size: 12px;'>
                <p>© 2024 Climate Intelligence Team<br>
                Professional Edition</p>
            </div>
            """, unsafe_allow_html=True)

        return selected_page

    def _render_sidebar_status(self) -> None:
        """Render system status in sidebar."""
        st.markdown("## 📊 System Status")

        try:
            data_summary = self.data_service.get_data_summary()

            # Status indicators
            status_color = "🟢" if data_summary.get('status') == 'Loaded' else "🔴"
            st.markdown(f"**Data Status:** {status_color} {data_summary.get('status', 'Unknown')}")

            quality_score = data_summary.get('data_quality_score', 0)
            quality_color = "🟢" if quality_score > 0.8 else "🟡" if quality_score > 0.5 else "🔴"
            st.markdown(f"**Data Quality:** {quality_color} {quality_score:.1%}")

            st.markdown(f"**Records:** {data_summary.get('records', 0):,}")
            st.markdown(f"**Countries:** {data_summary.get('countries', 0):,}")

        except Exception as e:
            logger.error(f"Status rendering failed: {e}")
            st.markdown("**Status:** ❌ Error")

    def _refresh_data(self) -> None:
        """Refresh data from source."""
        try:
            with st.spinner("Refreshing data..."):
                summary = self.data_service.refresh_data()

            status_components.render_success_message(
                f"Data refreshed successfully! {summary.get('records', 0):,} records loaded."
            )
            logger.info("Data refresh completed successfully")

        except Exception as e:
            logger.error(f"Data refresh failed: {e}")
            status_components.render_error_message(f"Data refresh failed: {str(e)}")

    def _show_data_info(self) -> None:
        """Show detailed data information."""
        try:
            data_summary = self.data_service.get_data_summary()

            with st.expander("📋 Detailed Data Information", expanded=True):
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Total Records", f"{data_summary.get('records', 0):,}")
                    st.metric("Data Quality", f"{data_summary.get('data_quality_score', 0):.1%}")
                    st.metric("Countries", data_summary.get('countries', 0))

                with col2:
                    st.metric("Event Types", data_summary.get('event_types', 0))
                    st.metric("Memory Usage", f"{data_summary.get('memory_usage_mb', 0):.1f} MB")

                    date_range = data_summary.get('date_range', ['N/A', 'N/A'])
                    st.markdown(f"**Date Range:** {date_range[0]} to {date_range[1]}")

                st.markdown(f"**Last Updated:** {data_summary.get('last_updated', 'Never')}")

        except Exception as e:
            logger.error(f"Data info display failed: {e}")
            status_components.render_error_message("Failed to load data information")

    def render_main_content(self, selected_page: str) -> None:
        """
        Render the main content area based on selected page.

        Args:
            selected_page: Name of the selected page
        """
        try:
            # Get page component
            page_info = self.pages.get(selected_page)
            if not page_info:
                st.error(f"Unknown page: {selected_page}")
                return

            page_component = page_info["component"]

            # Render page with error handling
            try:
                page_component.render(self.data_service)

            except ClimateIntelligenceError as e:
                logger.error(f"Page rendering failed with custom error: {e}")
                status_components.render_error_message(e.message, e.error_code)

            except Exception as e:
                logger.error(f"Page rendering failed: {e}")
                status_components.render_error_message(
                    f"Failed to render {selected_page} page. Please check logs for details.",
                    "Page Rendering Error"
                )

        except Exception as e:
            logger.error(f"Main content rendering failed: {e}")
            st.error("❌ **Critical Error:** Failed to render application content")

    def run(self) -> None:
        """Run the main application."""
        try:
            # Configure page
            self.configure_page()

            # Handle uncaught exceptions
            try:
                # Render sidebar and get selected page
                selected_page = self.render_sidebar()

                # Render main content
                self.render_main_content(selected_page)

            except Exception as e:
                logger.critical(f"Unhandled application error: {e}")
                st.error("❌ **Critical System Error:** Application encountered an unexpected error")
                st.exception(e)

                # Show recovery options
                st.markdown("## 🔧 Recovery Options")

                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("🔄 Reload Page"):
                        st.experimental_rerun()

                with col2:
                    if st.button("🏠 Go to Home"):
                        st.session_state.page_navigation = "Home"
                        st.experimental_rerun()

                with col3:
                    if st.button("🔧 Reset Application"):
                        # Clear session state
                        for key in list(st.session_state.keys()):
                            del st.session_state[key]
                        st.experimental_rerun()

        except Exception as e:
            logger.critical(f"Fatal application error: {e}")
            st.error("💥 **Fatal Error:** Application cannot continue")
            st.exception(e)


def main():
    """Application entry point."""
    try:
        # Create and run application
        app = ClimateIntelligenceApp()
        app.run()

    except Exception as e:
        # Final fallback error handling
        st.error(f"💥 **Fatal Initialization Error:** {e}")
        st.markdown("""
        ## 🆘 Emergency Recovery

        The application failed to initialize. Please try:

        1. **Check Data Files:** Ensure climate data files are available
        2. **Verify Configuration:** Check configuration files in `config/` directory
        3. **Review Logs:** Check application logs for detailed error information
        4. **Restart Application:** Try refreshing the page or restarting the server

        If the problem persists, please contact technical support.
        """)

        # Show technical details in expander
        with st.expander("🔧 Technical Details"):
            st.exception(e)


if __name__ == "__main__":
    main()