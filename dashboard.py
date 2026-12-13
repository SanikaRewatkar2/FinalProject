# Asmi_Kansagra(kzu9ts)
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from analysis import P3Analysis

# Load OPENAI_API_KEY from .env so summarize_generative() can access it
load_dotenv()

# Configure browser tab title and wide layout
st.set_page_config(
    page_title="Privacy Policy Parser (P3)",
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
    #Compares a live policy's metric against the 25th, 50th (median), and 75th percentiles of the 30-policy EDA baseline dataset.
    #so that user has a rough placement of the specfic metric
    q1, median, q3 = series.quantile([0.25, 0.50, 0.75])
    if value >= q3:
        return "Top 25% (More readable than most)" if higher_is_better else "Top 25% (Higher than 75% of policies)"
    elif value <= q1:
        return "Bottom 25% (Harder to read than most)" if higher_is_better else "Bottom 25% (Lower than 75% of policies)"
    return f"Typical (Median: {round(median, 2)})"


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

# --- HEADER ---
st.title("Privacy Policy Parser (P3)")
st.caption(
    "CS 4501: Privacy in the Internet Age: Translating dense privacy policies into quantitative metrics and plain English facts."
)

# --- TWO-TAB LAYOUT ---
tab_live, tab_eda = st.tabs(["Analyze a Policy Live", "30-Policy EDA Explorer"])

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
                        st.error(f"Scraping failed: {e}")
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
        "Summary statistics pre-computed from across 30 major tech, retail, media, and government websites."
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
        "Median Scope (Entropy)",
        f"{round(MEDIAN_ENTROPY, 2)}",
        f"Range: {eda_df['Entropy'].min()} – {eda_df['Entropy'].max()}"
    )

    st.markdown("---")
    st.subheader("Inspect an Individual Policy from the Dataset")

    # Format filenames into clean display names for the dropdown
    display_map = {
        fn.replace("_privacy_policy.txt", "").replace("_", " ").title(): fn
        for fn in eda_df["Filename"]
    }
    selected_label = st.selectbox("Select a Website Policy:", sorted(display_map.keys()))
    selected_filename = display_map[selected_label]
    row = eda_df[eda_df["Filename"] == selected_filename].iloc[0]

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Word Count", f"{int(row['Word Count']):,}")
    m2.metric("Time to Read", f"{row['Time To Read']} mins")
    m3.metric("Readability", f"{row['Readability']} / 100")
    m4.metric("Stopword %", f"{round(row['Stopword Proportion'] * 100)}%")
    m5.metric("Scope (Entropy)", f"{row['Entropy']}")

    st.markdown("**Generated Plain-English Summary:**")
    st.success(row["Summary"])

    st.markdown("---")
    st.subheader("Compare All 30 Policies")
    st.scatter_chart(
        eda_df,
        x="Word Count",
        y="Entropy",
        color="Readability"
    )
    st.caption("Strong positive correlation (r = 0.78) between policy Word Count and Scope of Information (Shannon Entropy).")

    with st.expander("View Full 30-Policy Metrics Table"):
        st.dataframe(eda_df.drop(columns=["Summary"]), use_container_width=True)
