# all imports
# website scraping and processing
# for beautifulsoup https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/
import requests
from bs4 import BeautifulSoup
# for selenium: https://www.geeksforgeeks.org/python/selenium-python-introduction-and-installation/
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# NLP stuff
# my source is https://www.geeksforgeeks.org/nlp/nltk-tutorial/
import nltk
# nltk.download('all') - hold off on this for now
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from nltk import pos_tag    
#nltk.download('wordnet')    
#nltk.download('omw-1.4') 
#nltk.download('averaged_perceptron_tagger_eng') 
#nltk.download("stopwords")
#nltk.download("punkt")
#nltk.download("punkt_tab")
import spacy
nlp = spacy.load("en_core_web_sm") # remember to call python -m spacy download en_core_web_sm before running!
from textstat.textstat import textstatistics
from pyAutoSummarizer.base import summarization

# general ease of processing
import re
import os
from math import log2

# backend class with all reading/processing/etc functionality so we don't clutter up the dashboard
class P3Analysis:
    # function to scrape privacy policy text from web - source is https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/
    # and also https://realpython.com/beautiful-soup-web-scraper-python/
    def scrape_policy_url(self, my_url) -> str:
        #Renders a dynamic webpage using headless Chrome (Selenium) and extracts clean privacy policy text using BeautifulSoup

        #requests.get() only fetched raw static HTML and gets blocked
        #selenium instead launches a real chrome browser capable of runnign Javascript
        chrome_options = Options()
        chrome_options.add_argument("--headless=new") #runs invisibly in the background
        chrome_options.add_argument("--disable-gpu") #prvents GPU rendering issues in headless mode
        chrome_options.add_argument("--no-sandbox") #stability flag for many OS environments
        #hiding Selenium automation flags so sites don't immediately serve a blank bot-block page
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option("useAutomationExtension", False)
        chrome_options.add_argument(
            "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
        )
        #spoof a standard macOS chrome user agent so that websites dont flag us as python bot

        #automatically downloaded and matched right Chrome diriver with webdriver mananger
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )

        try:
            driver.get(my_url) #rendering the dynamic webpage
            time.sleep(4)  # Allow dynamic JS content to finish rendering- added a second
            page_html = driver.page_source #now grabbing the fully rendered HTML after Javascript execution finishes
        finally:
            driver.quit()

        #NOW WE PARSE AND CLEAN WITH BEATIFULSOUP
        #using beautifulsoup to extract policy text from rendered HTML
        soup = BeautifulSoup(page_html, "html.parser")

        #remove navigation, headers, footers, and scripts (non-policy boilerplate stuff)
        for noisy_tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript"]):
            noisy_tag.decompose() #we dont want navigation links to screw metric data

        #search the entire cleaned <body> rather than stopping at an empty <main> wrapper
        body = soup.body
        if not body:
            return ""

        #unlike scrape_static_test (which only grabbed <p> tags), we extract headings, paragraphs, bullet lists, and table cells—where privacy policies list data categories and third-party sharing disclosures
        elements = body.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "th", "td"])

        #collapse extra whitespace/newlines inside each HTML element into clean single spaces
        lines = [re.sub(r"\s+", " ", el.get_text(" ", strip=True)) for el in elements]

        #filter out tiny 1-2 word UI remnants (short menu/button fragments like "Back to top", "Print") so they don'tartificially shorten average sentence length in fk_readability()
        cleaned_lines = [line for line in lines if len(line.split()) >= 3]

        #collapse extra whitespace/newlines inside each HTML element into clean single spaces
        return "\n\n".join(cleaned_lines)

    # function to extract fulltext of privacy policy from uploaded files (for testing purposes)
    def get_full_text_from_file(self, filepath):
        with open(filepath, "r", encoding="utf-8") as f: # open and read file - specify encoding as per https://stackoverflow.com/questions/9233027/unicodedecodeerror-charmap-codec-cant-decode-byte-x-in-position-y-character
            all_lines = f.readlines() # get all lines https://www.w3schools.com/python/ref_file_readlines.asp
            fulltext = "".join(all_lines) # join into array https://dnmtechs.com/pythons-join-method-a-replacement-for-phps-implode/
            fulltext = fulltext.replace("\n", " ") # replace newlines with spaces https://www.w3schools.com/python/ref_string_replace.asp
            return fulltext

    # function to preprocess text - remove punctuation, remove stopwords, tokenize, etc
    def full_preprocess_text(self, fulltext):
        # tokenize fulltext
        fulltext_tokens = word_tokenize(fulltext.lower()) # convert to lowercase
        # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/removing-stop-words-nltk-python/ and https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
        # gather stopwords
        stop_words = set(stopwords.words("english"))
        clean_fulltext_tokens = [
            word for word in fulltext_tokens
            if word not in stop_words and word.isalnum() # only select words if they aren't stopwords and are alphanumeric (i.e. not punctuation)
        ]
        return clean_fulltext_tokens

    # function to partially preprocess text - tokenize remove punctuation only
    def partial_preprocess_text(self, fulltext):
        # tokenize fulltext
        fulltext_tokens = word_tokenize(fulltext.lower()) # convert to lowercase
        # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
        clean_fulltext_tokens = [
            word for word in fulltext_tokens
            if word.isalnum() # only select words if they are alphanumeric (i.e. not punctuation)
        ]
        return clean_fulltext_tokens

    # function to count proportion of stopwords to assess % of superfluous/irrelevant language
    def calculate_stopword_proportion(self, fulltext):
        fulltext_tokens = self.partial_preprocess_text(fulltext) # get the tokenized stuff without punctuation
        # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/removing-stop-words-nltk-python/ and https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
        word_count = len(fulltext_tokens) # get the full word count
        # count stopwords
        if word_count == 0:
            return 0.0 #also to avoid ZeroDivisionError
        stop_words = set(stopwords.words("english"))
        stopword_count = 0
        for word in fulltext_tokens:
            if word in stop_words:
                stopword_count = stopword_count + 1
        return stopword_count / word_count # return proportion

    # function to calculate the lemma-level shannon entropy to measure scope of information
    def shannon_entropy(self, fulltext):
        fulltext_tokens = self.full_preprocess_text(fulltext) # no stopwords
        # source for lemmatization assistance: https://www.geeksforgeeks.org/python/python-lemmatization-with-nltk/
        lemmatizer = WordNetLemmatizer()
        tagged_tokens = pos_tag(fulltext_tokens) # tag each token with part of speech for easy lemmatization
        fulltext_lemmas = []
        # iterate over each token and process/lemmatize accordingly
        for token, tag in tagged_tokens:
            lemma_tag = "n" # default tag for processesing
            first_letter_tag = tag[0] # now get lemma tag from first letter of tag
            match first_letter_tag:
                case "J":
                    lemma_tag = "a"
                case "V":
                    lemma_tag = "v"
                case "N":
                    lemma_tag = "n"
                case "R":
                    lemma_tag = "r"
            fulltext_lemmas.append(lemmatizer.lemmatize(token, lemma_tag))
        #return fulltext_lemmas # test line
        # now get frequencies of each lemma: https://www.geeksforgeeks.org/python/python-list-frequency-of-elements/ and https://www.geeksforgeeks.org/python/python-dictionary-get-method/
        lemma_frequencies = {}
        for lemma in fulltext_lemmas:
            lemma_frequencies[lemma] = lemma_frequencies.get(lemma, 0) + 1
        # return lemma_frequencies # test line
        # time to calculate entropy: https://en.wikipedia.org/wiki/Entropy_(information_theory) and https://stackoverflow.com/questions/40496410/entropy-for-text-in-python
        # conert freq to proportions to calc entropy and then calculate entropy
        entropy = 0
        for lemma in lemma_frequencies:
            lemma_proportion = lemma_frequencies[lemma] / len(fulltext_lemmas)
            entropy = entropy - (lemma_proportion * log2(lemma_proportion))
        return entropy

    # function to calculate word count for, uh, verbosity comparison?
    def word_count(self, fulltext):
        fulltext_tokens = self.partial_preprocess_text(fulltext)
        return len(fulltext_tokens)

    # function to assess readability of text: https://www.geeksforgeeks.org/python/readability-index-pythonnlp/
    def fk_readability(self, fulltext):
        # I will be using the Flesch-Kincaid readability test as it is commonly used for assessing policy readability
        # reference is the GFG link up ahead and also https://en.wikipedia.org/wiki/Flesch%E2%80%93Kincaid_readability_tests
        # formula: score = 206.835 - 1.015(num_words / num_sentences) - 84.6(num_syllables / num_words)
        # range from 0-100, where a higher score means it's easier to read
        num_words = self.word_count(fulltext) # get the total number of words
        doc = nlp(fulltext) # setup spacy doc
        num_sentences = len(list(doc.sents)) # get total num sentences
        if num_words == 0 or num_sentences ==0:
            return 0.0 #so that its doesnt crash with ZeroDivisionError
        num_syllables = textstatistics().syllable_count(fulltext) # get total num syllables
        return (206.835 - (1.015*(float(num_words/num_sentences))) - (84.6*(float(num_syllables/num_words))))

    # function to measure average reading time in minutes
    # my algorithm is modified from https://pypi.org/project/readtime/ but I'm not using image weight
    def time_to_read(self, fulltext):
        # basicalluy time to read for an average human is 265 words per minute
        num_words = self.word_count(fulltext)
        return num_words / 265 # can modify to return seconds if you'd prefer

    # function for summarization
    # reference: https://pypi.org/project/pyautosummarizer/
    def summarize_generative(self, fulltext):
        s = summarization(fulltext, stop_words=['en'], lowercase=True, rmv_accents=True, rmv_special_chars=True, rmv_numbers=False)
        gen_sum = s.summ_abst_chatgpt(api_key = os.getenv("OPENAI_API_KEY"), query = 'Summarize the following privacy policy in 200 words and in easy-to understand English. Clearly state what all data is being collected and by whom. The final summary should be formatted in plaintext, with no markdown formatting (headers, bolding, italics, etc) or emojis.', model = 'gpt-4o-mini')
        return gen_sum

# main method to test
if __name__ == "__main__":
    analysis = P3Analysis()

    #JUST CHECKING TO SEE IF UPDATED WEBSCRAPING WORKS

    #print(analysis.scrape_static_test("https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/"))
    my_fulltext = analysis.get_full_text_from_file("./experiments/privacy_policies/walmart_privacy_policy.txt") # just set up to test for testing reasons

    # 2. Test your new dynamic scraper on 2-3 real privacy policy URLs
    test_urls = [
        "https://www.urbanoutfitters.com/help/privacy-policy",
        "https://www.github.com/site/privacy",
        "https://policies.google.com/privacy"
    ]

    for url in test_urls:
        print(f"\n--- Testing URL: {url} ---")
        scraped = analysis.scrape_policy_url(url)
        wc = analysis.word_count(scraped)
        print(f"Scraped Word Count: {wc}")
        if wc == 0:
            print("Blocked or empty page (0 words returned). Moving to next URL...")
            continue
        print(f"Readability: {round(analysis.fk_readability(scraped), 2)}")
        print(f"Entropy: {round(analysis.shannon_entropy(scraped), 2)}")
        print(f"Preview (first 300 chars): {scraped[:300]}...")

    #print(f"Word Count: {analysis.word_count(my_fulltext)} words")
    #print(f"Time to Read: {round(analysis.time_to_read(my_fulltext), 2)} mins")
    #print(f"Readability: {round(analysis.fk_readability(my_fulltext), 2)} out of 100")
    #print(f"Stopword Percentage: {round(analysis.calculate_stopword_proportion(my_fulltext), 2) * 100}%")
    #print(f"Scope of Information: {round(analysis.shannon_entropy(my_fulltext),2)}")
    #print(f"Summary: {analysis.summarize_generative(my_fulltext)}")