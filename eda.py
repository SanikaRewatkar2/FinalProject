# file for exploratory data analysis of selected privacy policies
# to calculate baseline/medium scores to assist with dashboard readability
# as well as adding initial metrics to a csv file to prevent AI reprompting and whatnot
from analysis import P3Analysis
import os
import csv
import statistics

class EDA_pipeline:
    def conduct_eda(self, policy_dir):
        my_analysis = P3Analysis()
        word_counts = []
        times_to_read = []
        readabilities = []
        stop_word_proportions = []
        entropies = []
        policies_data = []
        # so first read all files
        for e in os.scandir(policy_dir):
            if e.is_file: # if it's a file
                my_fulltext = my_analysis.get_full_text_from_file(e.path) # get fulltext
                # now get ALLLLLLL the metrics and store in arrays
                my_wordcount = my_analysis.word_count(my_fulltext)
                word_counts.append(my_wordcount)
                my_timetoread = my_analysis.time_to_read(my_fulltext)
                times_to_read.append(my_timetoread)
                my_readability = my_analysis.fk_readability(my_fulltext)
                readabilities.append(my_readability)
                my_stopwords = my_analysis.calculate_stopword_proportion(my_fulltext)
                stop_word_proportions.append(my_stopwords)
                my_entropy = my_analysis.shannon_entropy(my_fulltext)
                entropies.append(my_entropy)
                # create as dict and add to the data array
                my_policy_dict = {}
                my_policy_dict["Filename"] = os.path.basename(e.path)
                my_policy_dict["Word Count"] = my_wordcount
                my_policy_dict["Time To Read"] = round(my_timetoread,2)
                my_policy_dict["Readability"] = round(my_readability,2)
                my_policy_dict["Stopword Proportion"] = round(my_stopwords,2)
                my_policy_dict["Entropy"] = round(my_entropy,2)
                my_policy_dict["Summary"] = my_analysis.summarize_generative(my_fulltext)
                policies_data.append(my_policy_dict)

                # now append to a file so I can see stats per policy (so I don't have to call the darn thing over and over again)
                # help for append: https://www.geeksforgeeks.org/python/python-append-to-a-file/
                #with open("./eda_results_per_policy.txt", "a") as results_file:
                #    my_entry = [f"Metrics for {os.path.basename(e.path)}: \n", f"Word Count: {my_wordcount} words\n", f"Time To Read: {round(my_timetoread,2)} mins\n", f"Readability: {round(my_readability,2)} out of 100\n", f"Stopword Percentage: {round(my_stopwords,2)*100}%\n", f"Entropy: {round(my_entropy,2)}\n", "\n"] # help: https://www.geeksforgeeks.org/python/python-program-to-get-the-file-name-from-the-file-path/
                #    results_file.writelines(my_entry) # write entry to file
                #    results_file.close()
        # now calculate summaries and join into strings: https://docs.python.org/3/library/statistics.html#statistics.quantiles
        wordcount_quantiles = f"{round(min(word_counts),2)} {" ".join([str(round(q, 2)) for q in statistics.quantiles(word_counts)])} {round(max(word_counts),2)}"
        times_quantities = f"{round(min(times_to_read),2)} {" ".join([str(round(q, 2)) for q in statistics.quantiles(times_to_read)])} {round(max(times_to_read),2)}"
        readability_quantiles = f"{round(min(readabilities),2)} {" ".join([str(round(q, 2)) for q in statistics.quantiles(readabilities)])} {round(max(readabilities),2)}"
        stopword_quantiles = f"{round(min(stop_word_proportions),2)} {" ".join([str(round(q, 2)) for q in statistics.quantiles(stop_word_proportions)])} {round(max(stop_word_proportions),2)}"
        entropy_quantiles = f"{round(min(entropies),2)} {" ".join([str(round(q, 2)) for q in statistics.quantiles(entropies)])} {round(max(entropies),2)}"
        # and get correlations to establish what the "average privacy policy trends" are: https://docs.python.org/3/library/statistics.html#statistics.correlation
        # going to get correlations across wordcounts (time is directly proportional to wordcount so left out), readabilties, stopword props, and entropies
        wordcount_readability_corr = round(statistics.correlation(word_counts, readabilities), 4)
        wordcount_stopword_corr = round(statistics.correlation(word_counts, stop_word_proportions),4)
        wordcount_entropy_corr = round(statistics.correlation(word_counts, entropies),4)
        readability_stopword_corr = round(statistics.correlation(readabilities, stop_word_proportions),4)
        readability_entropy_corr = round(statistics.correlation(readabilities, entropies),4)
        stopword_entropy_corr = round(statistics.correlation(stop_word_proportions,entropies),4)

        # and write to file
        with open("./eda_results_summary.txt", "w") as summary_file:
            my_summary = [f"Final Metric Summaries: \n", f"Word Count: {wordcount_quantiles}\n", f"Time To Read: {times_quantities}\n", f"Readability: {readability_quantiles}\n", f"Stopword Proportion: {stopword_quantiles}\n", f"Entropy: {entropy_quantiles}\n", f"Correlation between Word Count and Readability: {wordcount_readability_corr}\n", f"Correlation between Word Count and Stopword Proportion: {wordcount_stopword_corr}\n", f"Correlation between Word Count and Entropy: {wordcount_entropy_corr}\n", f"Correlation between Readability and Stopword Proportion: {readability_stopword_corr}\n", f"Correlation between Readability and Entropy: {readability_entropy_corr}\n", f"Correlation between Stopword Proportion and Entropy: {stopword_entropy_corr}\n"] # help: https://www.geeksforgeeks.org/python/python-program-to-get-the-file-name-from-the-file-path/
            summary_file.writelines(my_summary) # write entry to file
            summary_file.close()

        # and create csv from dict of EVERYTHING
        # my source: https://www.geeksforgeeks.org/python/working-csv-files-python/
        fields = ["Filename", "Word Count", "Time To Read", "Readability", "Stopword Proportion", "Entropy", "Summary"]
        with open("./eda_policies_data.csv", "w") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(policies_data)
                
if __name__ == "__main__":
    pipeline = EDA_pipeline()
    pipeline.conduct_eda("./experiments/privacy_policies")