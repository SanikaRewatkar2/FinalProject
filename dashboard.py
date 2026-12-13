
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from analysis import P3Analysis
import altair as alt

# Load OPENAI_API_KEY from .env so summarize_generative() can access it
load_dotenv()

# Configure browser tab title and wide layout
st.set_page_config(
    page_title="Privacy Policy Parser (P3)",
    page_icon="🔍",
    layout="wide"
)


@st.cache_resource
def load_analyzer() -> P3Analysis:
    #initialized P3analysis
    return P3Analysis()


@st.cache_data
def load_eda_data() -> pd.DataFrame:
    #Loads pre-computed 30-policy EDA dataset from CSV
    return pd.read_csv("./eda_policies_data.csv", encoding="cp1252")


def get_quartile_benchmark(value: float, series: pd.Series, higher_is_better: bool = True) -> str:
    # Compares a live policy's metric against the 25th, 50th (median), and 75th percentiles
    q1, median, q3 = series.quantile([0.25, 0.50, 0.75])
    if value >= q3:
        return "Top 25% (Easier)" if higher_is_better else "Top 25% (High)"
    elif value <= q1:
        return "Bottom 25% (Harder)" if higher_is_better else "Bottom 25% (Low)"
    return f"Typical (Med: {round(median, 2)})"

def render_comparison_chart(baseline_df: pd.DataFrame, highlight_df: pd.DataFrame, highlight_label: str):

    #Renders the 30-policy scatter plot (Word Count vs. Entropy, colored by Readability) with a highlighted, black-outlined dot and bold label for the target policy.
    chart_base_df = baseline_df.copy()
    if "Company" not in chart_base_df.columns:
        chart_base_df["Company"] = chart_base_df["Filename"].apply(
            lambda fn: fn.replace("_privacy_policy.txt", "").replace("_", " ").title()
        )

    readability_color = alt.Color(
        "Readability:Q",
        scale=alt.Scale(scheme="viridis"),
        legend=alt.Legend(orient="bottom", title="Readability (0-100)", gradientLength=300)
    )

    base_points = (
        alt.Chart(chart_base_df)
        .mark_circle(size=95, opacity=0.85)
        .encode(
            x=alt.X("Word Count:Q", title="Word Count"),
            y=alt.Y("Entropy:Q", title="Information Density (Shannon Entropy)", scale=alt.Scale(zero=False)),
            color=readability_color,
            tooltip=[
                alt.Tooltip("Company:N", title="Company"),
                alt.Tooltip("Word Count:Q", format=","),
                alt.Tooltip("Time To Read:Q", title="Read Time (mins)"),
                alt.Tooltip("Readability:Q", title="Readability (0-100)"),
                alt.Tooltip("Entropy:Q", title="Info Density (Entropy)")
            ]
        )
    )

    highlight_ring = (
        alt.Chart(highlight_df)
        .mark_point(size=380, filled=True, stroke="black", strokeWidth=3)
        .encode(
            x="Word Count:Q",
            y=alt.Y("Entropy:Q", scale=alt.Scale(zero=False)),
            color=readability_color,
            tooltip=[
                alt.Tooltip("Company:N", title="Analyzed Policy"),
                alt.Tooltip("Word Count:Q", format=","),
                alt.Tooltip("Time To Read:Q", title="Read Time (mins)"),
                alt.Tooltip("Readability:Q", title="Readability (0-100)"),
                alt.Tooltip("Entropy:Q", title="Info Density (Entropy)")
            ]
        )
    )

    selected_text = (
        alt.Chart(highlight_df)
        .mark_text(dy=-18, fontWeight="bold", fontSize=13, color="black")
        .encode(
            x="Word Count:Q",
            y=alt.Y("Entropy:Q", scale=alt.Scale(zero=False)),
            text="Company:N"
        )
    )

    combined_chart = (base_points + highlight_ring + selected_text).resolve_scale(color="shared")
    st.altair_chart(combined_chart, use_container_width=True)

analyzer = load_analyzer()
eda_df = load_eda_data()

#pre-calculate dataset medians for dashboard comparisons
MEDIAN_WORDS = eda_df["Word Count"].median()
MEDIAN_TTR = eda_df["Time To Read"].median()
MEDIAN_READABILITY = eda_df["Readability"].median()
MEDIAN_STOPWORDS = eda_df["Stopword Proportion"].median()
MEDIAN_ENTROPY = eda_df["Entropy"].median()

#initialize session state so scraped results stay on screen across widget interactions
if "live_policy_text" not in st.session_state:
    st.session_state.live_policy_text = ""
if "live_summary" not in st.session_state:
    st.session_state.live_summary = ""
if "live_source_label" not in st.session_state:
    st.session_state.live_source_label = ""

# set purple color scheme


# --- BANNER IMAGE --- source is https://docs.streamlit.io/develop/api-reference/media/st.image
st.image("purple_squares.png", width="stretch")

# --- HEADER ---
st.title("Privacy Policy Parser (P3) 🔍")
st.caption(
    "CS 4501 — Privacy in the Internet Age: Translating dense privacy policies into quantitative stats and plain English facts."
)

# --- TWO-TAB LAYOUT ---
tab_live, tab_eda = st.tabs(["Analyze a Policy Live", "Policy Trend Explorer"])

# ==============================================================================
# TAB 1: LIVE POLICY SCRAPER & ANALYZER
# ==============================================================================
with tab_live:
    st.markdown("Enter a privacy policy URL to scrape dynamically via **Selenium + BeautifulSoup**, or paste text directly.")

    input_mode = st.radio(
        "Input Method:",
        ["Scrape from URL", "Paste Policy Text"],
        horizontal=True
    )

    if input_mode == "Scrape from URL":
        url_input = st.text_input(
            "Privacy Policy URL:",
            placeholder="e.g., https://www.github.com/site/privacy or https://policies.google.com/privacy"
        )
        if st.button("Scrape & Analyze URL", type="primary"):
            if not url_input.strip():
                st.warning("Please enter a valid URL first.")
            else:
                with st.spinner("Launching headless Chrome browser and extracting policy text..."):
                    try:
                        scraped_text = analyzer.scrape_policy_url(url_input.strip())
                        if analyzer.word_count(scraped_text) < 50:
                            st.error(
                                "0 or very few words were extracted. This site likely uses enterprise bot protection "
                                "(e.g., PerimeterX/Akamai) or login modals. Switch to 'Paste Policy Text' above to analyze it."
                            )
                        else:
                            st.session_state.live_policy_text = scraped_text
                            st.session_state.live_source_label = url_input.strip()
                            st.session_state.live_summary = ""  # Reset summary for new policy
                    except Exception as e:
                        st.error(f"Scraping failed, try pasting policy text instead — {e}")
    else:
        pasted_text = st.text_area(
            "Paste Full Privacy Policy Text:",
            height=220,
            placeholder="Copy and paste the privacy policy text here..."
        )
        if st.button("Analyze Pasted Text", type="primary"):
            if analyzer.word_count(pasted_text) < 20:
                st.warning("Please paste at least a full paragraph of policy text.")
            else:
                st.session_state.live_policy_text = pasted_text.strip()
                st.session_state.live_source_label = "Pasted Policy Text"
                st.session_state.live_summary = ""

    # Display results whenever valid policy text is stored in session state
    policy_text = st.session_state.live_policy_text
    if analyzer.word_count(policy_text) >= 20:
        st.markdown("---")
        st.subheader(f"The Stats — {st.session_state.live_source_label}")

        wc = analyzer.word_count(policy_text)
        ttr = round(analyzer.time_to_read(policy_text), 2)
        readability = round(analyzer.fk_readability(policy_text), 2)
        stop_prop = round(analyzer.calculate_stopword_proportion(policy_text), 2)
        entropy = round(analyzer.shannon_entropy(policy_text), 2)

        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric(
            "Word Count",
            f"{wc:,}",
            get_quartile_benchmark(wc, eda_df["Word Count"], higher_is_better=False)
        )
        col2.metric(
            "Time to Read",
            f"{ttr} mins",
            f"Dataset Median: {round(MEDIAN_TTR, 1)} mins"
        )
        col3.metric(
            "Readability (0-100)",
            f"{readability}",
            get_quartile_benchmark(readability, eda_df["Readability"], higher_is_better=True)
        )
        col4.metric(
            "Stopword %",
            f"{round(stop_prop * 100)}%",
            f"Dataset Median: {round(MEDIAN_STOPWORDS * 100)}%"
        )
        col5.metric(
            "Scope of Info (Entropy)",
            f"{entropy}",
            get_quartile_benchmark(entropy, eda_df["Entropy"], higher_is_better=False)
        )

        st.subheader("Where This Policy Stands vs. 30 Baseline Policies")
        live_point_df = pd.DataFrame([{
            "Company": "Live Policy",
            "Word Count": wc,
            "Time To Read": ttr,
            "Readability": readability,
            "Entropy": entropy
        }])
        render_comparison_chart(eda_df, live_point_df, "Live Policy (Analyzed)")
        st.caption(
            "The larger, bold dot shows your live policy plotted against the 30 baseline policies."
        )

        st.subheader("The Facts — Plain-English Summary")
        if not st.session_state.live_summary:
            with st.spinner("Generating plain-English summary via gpt-4o-mini..."):
                try:
                    st.session_state.live_summary = analyzer.summarize_generative(policy_text)
                except Exception as e:
                    st.warning(
                        f"Could not generate LLM summary (verify OPENAI_API_KEY is set in your .env file): {e}"
                    )

        if st.session_state.live_summary:
            st.info(st.session_state.live_summary)

        with st.expander("View Cleaned Policy Text"):
            st.write(policy_text)

# ==============================================================================
# TAB 2: 30-POLICY EDA BASELINE EXPLORER
# ==============================================================================
with tab_eda:
    st.subheader("Baseline Trends Across 30 Real Privacy Policies")
    st.markdown(
        "Summary statistics pre-computed from `eda.py` across 30 major tech, retail, media, and government websites."
    )

    b1, b2, b3, b4 = st.columns(4)
    b1.metric(
        "Median Word Count",
        f"{int(MEDIAN_WORDS):,}",
        f"Range: {int(eda_df['Word Count'].min()):,} – {int(eda_df['Word Count'].max()):,}"
    )
    b2.metric(
        "Median Read Time",
        f"{round(MEDIAN_TTR, 1)} mins",
        f"Range: {eda_df['Time To Read'].min()} – {eda_df['Time To Read'].max()} mins"
    )
    b3.metric(
        "Median Readability",
        f"{round(MEDIAN_READABILITY, 2)} / 100",
        f"Range: {eda_df['Readability'].min()} – {eda_df['Readability'].max()}"
    )
    b4.metric(
        "Median Info Density (Entropy)",
        f"{round(MEDIAN_ENTROPY, 2)}",
        f"Range: {eda_df['Entropy'].min()} – {eda_df['Entropy'].max()}"
    )

    st.markdown("---")
    st.subheader("Inspect an Individual Policy from the Dataset")

    # Add a clean Company display column to eda_df for tooltips, charts, and table display
    eda_df = eda_df.copy()
    eda_df["Company"] = eda_df["Filename"].apply(
        lambda fn: fn.replace("_privacy_policy.txt", "").replace("_", " ").title()
    )

    selected_label = st.selectbox("Select a Website Policy:", sorted(eda_df["Company"].tolist()))
    row = eda_df[eda_df["Company"] == selected_label].iloc[0]

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Word Count", f"{int(row['Word Count']):,}")
    m2.metric("Time to Read", f"{row['Time To Read']} mins")
    m3.metric("Readability", f"{row['Readability']} / 100")
    m4.metric("Stopword %", f"{round(row['Stopword Proportion'] * 100)}%")
    m5.metric("Info Density (Entropy)", f"{row['Entropy']}")

    st.markdown("**Generated Plain-English Summary:**")
    st.success(row["Summary"])

    st.markdown("---")
    st.subheader(f"Compare All 30 Policies (Highlighting: {selected_label})")

    # Base layer: all 30 policies colored by the Readability gradient with rich hover tooltips
    # Shared color scale with bottom gradient legend
    readability_color = alt.Color(
        "Readability:Q",
        scale=alt.Scale(scheme="viridis"),
        legend=alt.Legend(orient="bottom", title="Readability (0-100)", gradientLength=300)
    )

    # Base layer: all 30 policies colored by the Readability gradient with rich hover tooltips
    base_points = (
        alt.Chart(eda_df)
        .mark_circle(size=95, opacity=0.85)
        .encode(
            x=alt.X("Word Count:Q", title="Word Count"),
            y=alt.Y("Entropy:Q", title="Information Density (Shannon Entropy)", scale=alt.Scale(zero=False)),
            color=readability_color,
            tooltip=[
                alt.Tooltip("Company:N", title="Company"),
                alt.Tooltip("Word Count:Q", format=","),
                alt.Tooltip("Time To Read:Q", title="Read Time (mins)"),
                alt.Tooltip("Readability:Q", title="Readability (0-100)"),
                alt.Tooltip("Entropy:Q", title="Info Density (Entropy)")
            ]
        )
    )

    # Highlight layer: enlarges the selected company's dot and adds a bold dark ring
    selected_df = eda_df[eda_df["Company"] == selected_label]
    highlight_ring = (
        alt.Chart(selected_df)
        .mark_point(size=360, filled=True, stroke="black", strokeWidth=3)
        .encode(
            x="Word Count:Q",
            y=alt.Y("Entropy:Q", scale=alt.Scale(zero=False)),
            color=readability_color,
            tooltip=[
                alt.Tooltip("Company:N", title="Selected Company"),
                alt.Tooltip("Word Count:Q", format=","),
                alt.Tooltip("Time To Read:Q", title="Read Time (mins)"),
                alt.Tooltip("Readability:Q", title="Readability (0-100)"),
                alt.Tooltip("Entropy:Q", title="Info Density (Entropy)")
            ]
        )
    )

    # Direct text label right above the selected dot
    selected_text = (
        alt.Chart(selected_df)
        .mark_text(dy=-16, fontWeight="bold", fontSize=13, color="black")
        .encode(
            x="Word Count:Q",
            y=alt.Y("Entropy:Q", scale=alt.Scale(zero=False)),
            text="Company:N"
        )
    )

    combined_chart = (base_points + highlight_ring + selected_text).resolve_scale(color="shared")
    st.altair_chart(combined_chart, use_container_width=True)

    st.caption(
        f"Highlighted dot shows {selected_label}. Strong positive correlation (r = 0.78) between Word Count and Information Density (Entropy)."
    )

    with st.expander("View Full 30-Policy Metrics Table", expanded=True):
        display_cols = ["Company", "Word Count", "Time To Read", "Readability", "Stopword Proportion", "Entropy"]
        table_df = eda_df[display_cols].sort_values("Company").reset_index(drop=True)

        def highlight_selected_row(r):
            if r["Company"] == selected_label:
                return ["background-color: #fff3cd; color: #000000; font-weight: bold"] * len(r)
            return [""] * len(r)

        st.dataframe(
            table_df.style.apply(highlight_selected_row, axis=1),
            use_container_width=True,
            hide_index=True
        )

    # add footer: source is https://docs.streamlit.io/develop/api-reference/layout/st.bottom
    with st.bottom:
        st.caption("© 2026 Sanika Rewatkar and Asmi Kansagra")
