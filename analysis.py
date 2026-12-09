# all imports
# website scraping and processing
# for beautifulsoup https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/
import requests
from bs4 import BeautifulSoup

# NLP stuff
# my source is https://www.geeksforgeeks.org/nlp/nltk-tutorial/
import nltk
# nltk.download('all') - hold off on this for now
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
#nltk.download("stopwords")
#nltk.download("punkt")
#nltk.download("punkt_tab")
#nltk.download('vader_lexicon') # grab all the sentiment analysis stuff

# general ease of processing
import re


# backend class with all reading/processing/etc functionality so we don't clutter up the dashboard
class P3Analysis:
    # function to scrape privacy policy text from web - source is https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/
    # and also https://realpython.com/beautiful-soup-web-scraper-python/
    def scrape_static_test(self, my_url):
        response = requests.get(my_url) # get text
        scraped_html = BeautifulSoup(response.content, "html.parser")
        # print(scraped_html)
        #allcontent = scraped_html.find("body").find("article").find_all(class_=re.compile(r"content"))
        only_text_html = scraped_html.find("body").find_all("p")
        # ok now get just the text not html
        alltext = ""
        #for content in allcontent:
            #only_text_html = content.find_all(["h1", "h2", "h3", "h4", "p", "ul", "ol", "li", "th", "td"]) # thank you to https://stackoverflow.com/questions/20648660/python-beautifulsoup-give-multiple-tags-to-findall
        #    only_text_html = content.find_all("p") # mini that only gets paragraph text even though I know that's not all relevant content on a page aaa
        for element in only_text_html:
            alltext = alltext + element.text + " "
        return alltext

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

    # function to count proportion of stopwords to see if this is ANY assessment of ambiguity at all
    def calculate_stopword_proportion(self, fulltext):
        fulltext_tokens = self.partial_preprocess_text(fulltext) # get the tokenized stuff without punctuation
        # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/removing-stop-words-nltk-python/ and https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
        word_count = len(fulltext_tokens) # get the full word count
        # count stopwords
        stop_words = set(stopwords.words("english"))
        stopword_count = 0
        for word in fulltext_tokens:
            if word in stop_words:
                stopword_count = stopword_count + 1
        return stopword_count / word_count # return proportion

if __name__ == "__main__":
    analysis = P3Analysis()
    print(analysis.scrape_static_test("https://www.geeksforgeeks.org/python/implementing-web-scraping-python-beautiful-soup/"))