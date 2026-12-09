# a test with nltk NLP library on privacy policy plaintext
# my source is https://www.geeksforgeeks.org/nlp/nltk-tutorial/
import nltk
# nltk.download('all') - hold off on this for now
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.sentiment.vader import SentimentIntensityAnalyzer
#nltk.download("stopwords")
#nltk.download("punkt")
#nltk.download("punkt_tab")
#nltk.download('vader_lexicon') # grab all the sentiment analysis stuff

# get the spaCy and pytextrank stuff for keyword extraction
#import spacy
#import pytextrank
#nlp = spacy.load("en_core_web_lg")
#nlp.add_pipe("textrank")

# function to extract fulltext of privacy policy from uploaded files
def get_full_text(filepath):
    with open(filepath, "r", encoding="utf-8") as f: # open and read file - specify encoding as per https://stackoverflow.com/questions/9233027/unicodedecodeerror-charmap-codec-cant-decode-byte-x-in-position-y-character
        all_lines = f.readlines() # get all lines https://www.w3schools.com/python/ref_file_readlines.asp
        fulltext = "".join(all_lines) # join into array https://dnmtechs.com/pythons-join-method-a-replacement-for-phps-implode/
        fulltext = fulltext.replace("\n", " ") # replace newlines with spaces https://www.w3schools.com/python/ref_string_replace.asp
        return fulltext

# function to preprocess text - remove punctuation, remove stopwords, tokenize, etc
def full_preprocess_text(fulltext):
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
def partial_preprocess_text(fulltext):
    # tokenize fulltext
    fulltext_tokens = word_tokenize(fulltext.lower()) # convert to lowercase
    # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
    clean_fulltext_tokens = [
        word for word in fulltext_tokens
        if word.isalnum() # only select words if they are alphanumeric (i.e. not punctuation)
    ]
    return clean_fulltext_tokens

# function to count proportion of stopwords to see if this is ANY assessment of ambiguity at all
def calculate_stopword_proportion(fulltext):
    fulltext_tokens = partial_preprocess_text(fulltext) # get the tokenized stuff without punctuation
    # now cleanup and filter: sources are: https://www.geeksforgeeks.org/nlp/removing-stop-words-nltk-python/ and https://www.geeksforgeeks.org/nlp/how-to-remove-punctuations-in-nltk/
    word_count = len(fulltext_tokens) # get the full word count
    # count stopwords
    stop_words = set(stopwords.words("english"))
    stopword_count = 0
    for word in fulltext_tokens:
        if word in stop_words:
            stopword_count = stopword_count + 1
    return stopword_count / word_count # return proportion

# function to conduct sentiment analysis
def sentiment_analysis(fulltext):
    #fulltext_tokens = full_preprocess_text(fulltext) # get only non-stopword non-punctuation tokens
    #reconstructed_fulltext = " ".join(fulltext_tokens) # reconstruct cleaned tokens
    #print(reconstructed_fulltext)
    # source: https://www.geeksforgeeks.org/nlp/facebook-sentiment-analysis-using-python/
    my_sentiment_analyzer = SentimentIntensityAnalyzer()
    return my_sentiment_analyzer.polarity_scores(fulltext) # analyze fulltext

'''
# function to extract and rank keyphrases:
def rank_phrases(fulltext):
    doc = nlp(fulltext) # get a spaCy doc of the fulltext - https://pypi.org/project/pytextrank/
    for phrase in doc._.phrases:
        print(f"{phrase.text}: rank - {phrase.rank}, count - {phrase.count}")

# function to generate a summary of the text: https://www.geeksforgeeks.org/nlp/text-summarization-in-nlp/
def summarize(fulltext):
    #fulltext_tokens = full_preprocess_text(fulltext) # get only non-stopword non-punctuation tokens
    #reconstructed_fulltext = " ".join(fulltext_tokens) # reconstruct cleaned tokens
    #print(reconstructed_fulltext)
    doc = nlp(fulltext)
    raw_summary = doc._.textrank.summary()
    fulltext_summary = ""
    for sentence in raw_summary:
        fulltext_summary = fulltext_summary + str(sentence)
    return fulltext_summary
'''

if __name__ == "__main__":
    my_fulltext = get_full_text("./privacy_policies/amazon_privacy_policy.txt") # just set up to test for testing reasons
    print(f"Proportion of stopwords: {calculate_stopword_proportion(my_fulltext)}")
    print(f"Sentiment analysis score: {sentiment_analysis(my_fulltext)}")
    #print(f"Phrase ranking: {rank_phrases(my_fulltext)}")
    #print(summarize(my_fulltext))