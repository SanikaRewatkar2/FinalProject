# a test with nltk NLP library on privacy policy plaintext
# my source is https://www.geeksforgeeks.org/nlp/nltk-tutorial/
import nltk
# nltk.download('all') - hold off on this for now

# function to extract fulltext of privacy policy from uploaded files
def get_full_text(filepath):
    with open(filepath, "r") as f: # open and read file
        all_lines = f.readlines() # get all lines https://www.w3schools.com/python/ref_file_readlines.asp
        fulltext = "".join(all_lines) # join into array https://dnmtechs.com/pythons-join-method-a-replacement-for-phps-implode/
        fulltext = fulltext.replace("\n", " ") # replace newlines with spaces https://www.w3schools.com/python/ref_string_replace.asp
        return fulltext

if __name__ == "__main__":
    print(get_full_text("./privacy_policies/test_privacy_policy.txt")) # just set up to test for testing reasons