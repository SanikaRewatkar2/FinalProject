# P3: Privacy Policy Parser
P3 is a locally-hosted Streamlit dashboard application that allows users to view details and a plain-English summary of a website's privacy policy. It also contains information on 30 existing privacy policies as a standard for comparison.

## Getting Started:
First, start your virtual environment. Once your environment has been created, ensure that all required packages are downloaded by running the following in your terminal.
> pip install -r requirements.txt

Then, download en_core_web_sm by entering the subsequent line into your terminal. This will ensure that spaCy, the module used for readability calculation, runs properly.
> python -m spacy download en_core_web_sm

Then, download the required NLTK tokenizers and corpora by running the following command in your terminal:
> python -c "import nltk; nltk.download(['punkt', 'punkt_tab', 'stopwords', 'wordnet', 'omw-1.4', 'averaged_perceptron_tagger_eng'])"

Finally, our dashboard uses OpenAI's gpt-4o-mini model to summarize privacy policies into plain english. Configure a .env file with the following included.
> OPENAI_API_KEY = your_api_key

## Repo Structure:
- **experiments\privacy policies:** Contains the privacy policies of 30 websites. This data was used for exploratory data analysis to establish the baseline metrics for privacy policies and test summarization functionality. The websites from which policies were scraped were:
    - Amazon
    - Anthropic
    - BBC
    - Canva
    - ChatGPT
    - Discord
    - Domino's Pizza
    - The Environmental Protection Agency (EPA)
    - GitHub
    - Google
    - Grubhub
    - LinkedIn
    - The National Aeronautics and Space Administration (NASA)
    - Netflix
    - The National Park Service (NPS)
    - Pinterest
    - The American Red Cross
    - Reddit
    - Reuters
    - Sierra Club
    - Spotify
    - Stack Overflow
    - Taco Bell
    - TikTok
    - Tumblr
    - Urban Outfitters
    - Walmart
    - Weather.com
    - Zoom
- **analysis.py:** Contains the business logic that powers our dashboard in a class called *P3Analysis*, as well as a main method for testing. The methods included in this class are described below.
    - **scrape_policy_url(my_url):** given a privacy policy URL as a string, launches a headless Google Chrome browser via Selenium to render dynamic JavaScript content, strips navigation/boilerplate tags (`<nav>`, `<header>`, `<footer>`, `<script>`, `<style>`, `<aside>`, `<noscript>`) using BeautifulSoup, and returns clean policy text across headings, paragraphs, lists, and tables (`h1`–`h6`, `p`, `li`, `th`, `td`).
        - *Note:* ensure that you have Google Chrome downloaded on your machine.
    - **get_fulltext_from_file(filepath):** reads the full text of a privacy policy from a plaintext file.
    - **full_preprocess_text(fulltext):** given the full text of a policy as a string, return a tokenized array of the text with stopwords and punctuation removed.
    - **partial_preprocess_text(fulltext):** given the full text of a policy as a string, return a tokenized array of the text with punctuation removed.
    - **calculate_stopword_proportion(fulltext):** given the full text of a policy as a string, return the proportion of stopwords in the text relative to full word count as a floating-point decimal between 0 and 1.
    - **shannon_entropy(fulltext):** given the full text of a policy as a string, return the Shannon Entropy (i.e. a measure of the information density) of the text calculated from the frequency of its non-stopword lemmas. Returns a floating-point decimal number. Larger entropies indicate a greater density of information.
    - **word_count(fulltext):** given the full text of a policy as a string, return the word count as an integer.
    - **fk_readability(fulltext):** given the full text of a policy as a string, return its Flesch Readability Index as an floating point decimal less than or equal to 100.00. Higher indices mean that a text is more readable.
    - **time_to_read(fulltext):** given the full text of a policy as a string, return the estimated time it takes to read the full text in minutes as a floating-point decimal. This is calculated as a function of word count.
    - **summarize_generative(fulltext):** given the full text of a policy as a string, return an LLM-generated 200-word summary of which data is collected and by whom. Utilizes the gpt-4o-mini model.
- **eda.py:** Contains the exploratory data analysis (EDA) pipeline for analyzing the 30 privacy policies in **experiments\privacy_policies** and determining baseline metrics. Contains a class called EDA_pipeline. Writes metrics and other statistical calculation results to files.
    - **conduct_eda(policy_dir):** given the path to a directory with privacy policies, calculate metrics and summarize each policy using the methods in analysis.py. Write the metrics for each policy into **eda_results_per_policy.txt** and the metrics and summary for each policy into **eda_policy_data.csv**. Calculate the 5-number summary for each metric and determine correlations between metrics; write this data to **eda_results_summary.txt**.
- **eda_policy_data.csv:** csv file that contains the metrics and summaries for all privacy policies in **experiments\privacy_policies**. Created by running **eda.py**.
- **eda_results_per_policy.txt:** txt file that contains the metrics for all privacy policies in **experiments\privacy_policies**. Created by running **eda.py**.
- **eda_policy_data.csv:** txt file that contains 5-number summaries for metrics of all privacy policies in **experiments\privacy_policies**, as well as correlations for metrics. Used as baselines for metrics gathered from running dashboard. Created by running **eda.py**.
- **dashboard.py:** Streamlit web application featuring a two-tab interface:
    - **Analyze a Policy Live:** Scrapes a privacy policy from a live URL (or accepts pasted raw text as a fallback for bot-protected sites), computes the five linguistic metrics benchmarked against the 30-policy dataset quartiles, plots the policy on an interactive Altair scatter chart, and generates a plain-English summary via `gpt-4o-mini`.
    - **30-Policy EDA Explorer:** Displays aggregate baseline medians/ranges across the 30 pre-analyzed policies, lets users inspect individual company metrics and summaries, and highlights the selected policy on both an interactive Altair scatter chart and a sortable metrics table.

## Activating Dashboard:
With your virtual environment activated and `.env` configured, launch the Streamlit dashboard locally by running:
> streamlit run dashboard.py

The application will open in your default browser at `http://localhost:8501`.
