"""
Dashboard for Panama Canal × El Niño impact model.

Streamlit app providing scenario selection, visualization, and
interactive exploration of model outputs.
"""

import streamlit as st


def main():
    """Main Streamlit app entry point."""
    st.set_page_config(
        page_title="Panama Canal × El Niño Impact Model",
        layout="wide",
    )

    st.title("Panama Canal × El Niño Impact Model")
    st.markdown("""
        ### Quantitative model of El Niño 2026–27 impact on Panama Canal capacity
        and global maritime logistics.
        """)

    # Scenario selector
    scenario = st.selectbox(
        "Select scenario",
        options=["Moderate", "Strong", "Super"],
        help="Three scenarios based on ONI forecasts (June 2026)",
    )

    st.info(
        f"**Scenario: {scenario}**\n\n"
        "Modeling logic coming soon. Dashboard currently in placeholder state."
    )

    st.markdown("""---""")

    st.markdown("### Next Steps")
    st.markdown("""
        1. **Calibrate layers** — Use 2024 El Niño event as anchor
        2. **Connect to data sources** — NOAA ONI, Canal Authority, freight indices
        3. **Implement scenario logic** — Execute five-layer cascade per quarter
        4. **Add visualizations** — Time series, sensitivity analysis, route impacts
        5. **Deploy** — Containerize and share with stakeholders
        """)


if __name__ == "__main__":
    main()
