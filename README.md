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
| fastText embeddings | 79% |
| **Features + embeddings** | **84%** |

The logistic regression results use shuffled 5-fold stratified cross-validation. The two cutoff methods were tuned and scored on the same 100 words, so their numbers are slightly optimistic. fastText is trained with one worker thread, so the numbers are exactly reproducible. Earlier multi-threaded runs gave 74–76% and 77–80%, so the embedding results move by a few points with the random start.

## Key findings
- **74 stop words make up 44% of all words** in the 693 labeled news articles.
- Native speakers agree only moderately on stop words (Cohen's κ = 0.40–0.51), so the task is hard even for humans.
- The strongest signal: stop words appear next to **many different words** for how frequent they are.
- The model found new stop words nobody had labeled, such as *dingih*, *sungih* and *hrangih* (forms with suffixes).
- Topic classifier (chin / myanmar / world / religion, 693 articles): **~91% macro-F1** (90.6% ± 2.7 over 25 repeated runs). Removing stop words gives a small gain (about 1 point, within the run-to-run spread) and removes 44% of the words the model reads.
- Pitfall found: pandas reads the Falam word **"nan"** as a missing value.

## Does a big transformer do better?
I fine-tuned **XLM-R** (`xlm-roberta-base`, ~280M parameters) on the same 693 articles and the same 5 folds as the TF-IDF model (Google Colab, T4 GPU).

| Model | All words | My stop list |
|---|---|---|
| **TF-IDF + logistic regression** | **89.5%** ± 2.7 | **91.2%** ± 2.4 |
| XLM-R (fine-tuned) | 69.8% ± 3.3 | 68.6% ± 7.6 |

*macro-F1, shuffled 5-fold stratified cross-validation*

- The simple model wins by about **20 points** and varies less between folds.
- XLM-R wasn't trained on Falam. It splits each word into **1.85 pieces** on average, and it breaks the letter **ṭ** off its word (*ṭha* → `ṭ` + `ha`).
- With a 256-piece limit, XLM-R only reads the first ~140 words of each article. TF-IDF reads every word.
- Removing stop words doesn't reliably help XLM-R: it does better in only 2 of 5 folds, and the average even drops slightly.
- GPU training isn't fully repeatable: an earlier run of the same code gave 70.4% / 72.3%. Even the direction of the stop word effect changed between runs, so there is no reliable effect for XLM-R.

## Visualizations

**Which method finds stop words best?**
![Method comparison](reports/method_comparison.png)

**Why it works:** stop words combine with many more different words than their frequency suggests.
![Neighbor diversity](reports/figures/neighbors.png)

**What the topic classifier learned:** the top 10 words for each topic.
![Top words per topic](reports/figures/topic_words.png)

**Simple beats big:** TF-IDF vs. fine-tuned XLM-R on Falam topic classification.
![TF-IDF vs. XLM-R](reports/figures/model_comparison.png)

Interactive versions of the charts are in `reports/viz_*.html`.

## Project structure
```
src/        cleaning scripts + Streamlit app
notebooks/  01 explore · 02 stop words · 03 topic classifier · 04 XLM-R (Colab GPU)
reports/    stop word list, results, charts
```

## Run it yourself
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run src/app.py
```

To re-run the notebooks: `pip install -r requirements-dev.txt`. Notebook 04 needs a GPU (it was run on Google Colab).

## Limitations
- Only 100 gold-labeled words
- Topic labels come from website URLs (weak labels), and Chin vs. Myanmar news overlap
- fastText neighbors reflect spelling more than meaning on a corpus this small
- XLM-R was trained with one setup only (4 epochs, 256 pieces, no tuning), so a tuned or longer-input transformer might close part of the gap

## Author
Joshua Vanbawihumhim, native Falam speaker, student of AI Programming & Data Analytics. [https://www.linkedin.com/in/joshua-vanbawihumhim-142750443/]