# Falam NLP Toolkit

The first stop word list and topic classifier for **Falam Chin**, a low-resource language from Chin State, Myanmar.

🔗 **Live demo:** [https://falamnlptoolkit.streamlit.app]
🤗 **Stop word list on Hugging Face:** https://huggingface.co/datasets/joshfr/falam-stopwords

## Why
Falam Chin has almost no NLP tools. Stop words (words like *ih*, *a*, *cu*) carry little meaning, but they make up a large part of every text. This project finds them with data and machine learning, checks them with native speakers, and shows what they do for a real task: news topic classification.

## Data
- **MADLAD-400** (Falam, `cfm`): 3,405 web documents, ~2.8M words, cleaned for this project
- **Bible books** (© Myanmar Bible Society 2006): used for analysis only, **not published**
- **Gold labels:** 100 frequent words labeled by 3 native speakers

## Methods
| Method | Accuracy |
|---|---|
| Always "stop" (baseline) | 57% |
| Document frequency cutoff | 66% |
| Entropy cutoff | 58% |
| Logistic regression, frequency features | 61% |
| + neighbor diversity features | 72% |
| fastText embeddings | 76% |
| **Features + embeddings** | **80%** |

The logistic regression results use shuffled 5-fold stratified cross-validation. The two cutoff methods were tuned and scored on the same 100 words, so their numbers are slightly optimistic.

## Key findings
- **74 stop words make up 44% of all words** in the 693 labeled news articles.
- Native speakers agree only moderately on stop words (Cohen's κ = 0.40–0.51), so the task is hard even for humans.
- The strongest signal: stop words appear next to **many different words** for how frequent they are.
- The model found new stop words nobody had labeled, such as *dingih*, *sungih* and *hrangih* (forms with suffixes).
- Topic classifier (chin / myanmar / world / religion, 693 articles): **~91% macro-F1** (90.6% ± 2.7 over 25 repeated runs). Removing stop words gives a small gain (about 1 point, within the run-to-run spread) and removes 44% of the words the model reads.
- Pitfall found: pandas reads the Falam word **"nan"** as a missing value.

## Visualizations

**Which method finds stop words best?**
![Method comparison](reports/method_comparison.png)

**Why it works:** stop words combine with many more different words than their frequency suggests.
![Neighbor diversity](reports/figures/neighbors.png)

**What the topic classifier learned:** the top 10 words for each topic.
![Top words per topic](reports/figures/topic_words.png)

Interactive versions of the charts are in `reports/viz_*.html`.

## Project structure
```
src/        cleaning scripts + Streamlit app
notebooks/  01 explore · 02 stop words · 03 topic classifier
reports/    stop word list, results, charts
```

## Run it yourself
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py
```

## Limitations
- Only 100 gold-labeled words
- Topic labels come from website URLs (weak labels), and Chin vs. Myanmar news overlap
- fastText neighbors reflect spelling more than meaning on a corpus this small

## Author
Joshua Vanbawihumhim, native Falam speaker, student of AI Programming & Data Analytics. [https://www.linkedin.com/in/joshua-vanbawihumhim-142750443/]