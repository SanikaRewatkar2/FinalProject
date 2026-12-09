# a centralized place for summarizing privacy policy info
# we will be using the PEGASUS transformer here
# my source for this section is https://www.geeksforgeeks.org/nlp/text-summarization-in-nlp/

# all the imports
from transformers import pipeline
from transformers import PegasusForConditionalGeneration, PegasusTokenizer

# function to extract fulltext of privacy policy from uploaded files
# for testing - in the final version I will probably use BeautifulSoup or something else
def get_full_text(filepath):
    with open(filepath, "r", encoding="utf-8") as f: # open and read file - specify encoding as per https://stackoverflow.com/questions/9233027/unicodedecodeerror-charmap-codec-cant-decode-byte-x-in-position-y-character
        all_lines = f.readlines() # get all lines https://www.w3schools.com/python/ref_file_readlines.asp
        fulltext = "".join(all_lines) # join into array https://dnmtechs.com/pythons-join-method-a-replacement-for-phps-implode/
        fulltext = fulltext.replace("\n", " ") # replace newlines with spaces https://www.w3schools.com/python/ref_string_replace.asp
        return fulltext

# function to summarize the privacy policy fulltext
def summarize_abstractive_pegasus(fulltext):
    # Pick model + load pretrained tokenizer
    model_name = "google/pegasus-xsum"
    pegasus_tokenizer = PegasusTokenizer.from_pretrained(model_name)
    pegasus_model = PegasusForConditionalGeneration.from_pretrained(model_name)

    # Create tokens
    tokens = pegasus_tokenizer(fulltext, truncation=True, padding="longest", return_tensors="pt")

    # Encode + decode summary
    encoded_summary = pegasus_model.generate(**tokens)
    print(encoded_summary)
    decoded_summary = pegasus_tokenizer.decode(encoded_summary[0], skip_special_tokens=True)

    # pipeline-based method
    #summarizer = pipeline(
    #    "summarization", 
    #    model=model_name, 
    #    tokenizer=pegasus_tokenizer, 
    #    framework="pt"
    #)

    #summary = summarizer(fulltext, min_length=30, max_length=150)
    #return(summary[0]["summary_text"])
    return(decoded_summary)


# source for this is https://www.ibm.com/think/tutorials/abstractive-text-summarization
def summarize_abstractive_bart(fulltext):
    # setup summary pipeline
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    # now get summary
    summary = summarizer(fulltext, min_length=30, max_length=150)
    return(summary[0]["summary_text"])

if __name__ == "__main__":
    my_fulltext = get_full_text("./privacy_policies/urban_outfitters_privacy_policy.txt") # just set up to test for testing reasons
    print(summarize_abstractive_bart(my_fulltext))
