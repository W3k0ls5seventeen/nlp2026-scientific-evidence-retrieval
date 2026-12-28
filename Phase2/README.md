# Team 25 midterm milestone

Tianhang Wang (2311601), NLP 2026 Track B, 16 December 2026

[Midterm report](../NLP2026_Team25_Demo/Phase2/Team25_Milestone.pdf) / [Progress slides](../NLP2026_Team25_Demo/Phase2/Team25_Milestone_Slides.pdf) / [Recorded results](results/summary.json)

## Run the demo

From the repository root, use a 64-bit Python environment. The recorded run used Python 3.14.4 on Windows 11 and CPU inference. These PowerShell commands set up the environment, download the dataset and model, build the index and start the local server.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Phase2/requirements.txt
.\.venv\Scripts\python.exe Phase2/assets.py
.\.venv\Scripts\python.exe Phase2/index_corpus.py
.\.venv\Scripts\python.exe Phase2/demo.py
```

After setup, run just the last command. Wait for the ready message, then open [the demo](http://127.0.0.1:8766/). To use another port, pass `--port 8770` and open the address the server prints. Stop the server with Ctrl+C.

Choose **Glial calcium waves** to reproduce the report screenshot. Click the green paper in the MiniLM column to read the abstract and compare its ranks (16, 2, 2). **eRNAs** shows a paper entering the top ten after fusion (13, 12, 8). **DESMOND** shows one dropping out (5, 40, 13). The demo applies SciFact labels after ranking. For new claims, open the abstracts to inspect the evidence yourself.

If Hugging Face is unreachable, use `Phase2/assets.py --mirror` to obtain the model from ModelScope. The original run used the [BEIR SciFact archive](https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip) and [ModelScope](https://www.modelscope.cn/models/sentence-transformers/all-MiniLM-L6-v2) files matching the [MiniLM snapshot](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41). The download script checks every SHA-256 in `sha256.json`. A mismatch stops execution. The original BEIR archive also matched the [published MD5](https://github.com/beir-cellar/beir#-available-datasets). The directories `data` and `models` at the repository root contain local resources and caches. All retrieval and evaluation after setup runs offline.

## Replay the progress talk

1. Choose **DESMOND** (query 1156) and open the fifth BM25 result. The panel shows document 12584053 at ranks 5, 40 and 13. Only the keyword list displays the paper in its first ten results.
2. To try the other claim about that study, paste the original query 1158 exactly as it appears in SciFact, including its wording.

   > The DESMOND program demonstrates no significant impact on lifestyles outcomes.

   Open the first BM25 result. The same paper now ranks 1, 77 and 5. The score needed for tenth place changes with the query.
3. Run `python Phase2/slide_results.py` to reproduce the scores, the hit counts for results 1 through 10, and the breakdown of the 31 misses using only Python and the recorded development rankings. The script counts each query once at each cutoff if any relevant document appears. Comparing all three lists means inspecting more results than reading a single list.

## Check the published results or repeat the experiments

With the archive and NumPy installed, run `.\.venv\Scripts\python.exe Phase2/verify.py` to check the saved scores, all six fusion configurations and the extra input-window experiment without loading MiniLM. Run Python with assertions enabled.

To generate a fresh set of results after building the index, run the commands below. They replace local files under `Phase2/results/`. Use a separate checkout to preserve the recorded timings for comparison.

```powershell
.\.venv\Scripts\python.exe Phase2/evaluate.py
.\.venv\Scripts\python.exe Phase2/analyze_cases.py
.\.venv\Scripts\python.exe Phase2/window_check.py
.\.venv\Scripts\python.exe Phase2/verify.py
```

## Reading the results

The development set comprises 200 distinct query IDs from 809 labeled training queries. Sampling uses Python Random(42) without replacement from numerically sorted IDs. The evaluator reads training judgments only. It matches selected IDs to the shared queries file and never evaluates the 300 BEIR test claims. The corpus contains the same 5,183 documents for every method.

| File under results | Purpose |
| --- | --- |
| dev.jsonl | One line per claim with ID, judged IDs, three top-100 rankings, four metrics and measured times |
| summary.json | Software versions, settings, corpus hashes, mean metrics, paired intervals, sensitivity and hit groups |
| cases.json | Per-document ranks for the three demo examples and the single-positive length comparison |
| window_check.jsonl | Additional 200 pairs of MiniLM and RRF rankings for the first and last windows |
| window_summary.json | Changes in nDCG@10, Recall@10 and query counts for the window experiment |

For the long-abstract example, look up query ID `18` and document ID `22942787` in both JSONL files. Rank is the one-based position of the document in each list. MiniLM moves it from 44 to 15 and RRF moves it from 14 to 7.

The main comparison uses BM25 with k1 = 1.2 and b = 0.75, normalized 384-dimensional MiniLM vectors and RRF with c = 60 and 100 candidates per list. The recorded run used an Intel Core i9-13980HX CPU with six PyTorch threads. Building the BM25 index took 0.90 s. Encoding the corpus and saving the 7.59 MiB matrix took 100.10 s after loading the model.

The BM25 implementation uses unique lowercase query terms, document term frequencies and positive log-smoothed IDF. The full-text lexical index retains numbers and negations. MiniLM uses normalized embeddings and exact cosine scores. RRF combines the two lists by summing reciprocal shifted ranks. A missing document contributes zero. Ties resolve by ascending document ID as a string. The diagnostic compares the first window with the maximum of the first and last window scores. Both windows allow 254 content tokens and two special tokens.

The primary comparison uses the proposal defaults. The sensitivity analysis varies the RRF constant over 20, 60 and 100 and candidate depth over 50 and 100. The best development setting is a candidate for a future frozen run. For the 95% intervals the script resamples paired query differences 1,000 times with NumPy seed 42. These intervals describe the sampled queries and do not account for related claims sharing evidence documents.

## Rebuild the English PDFs

Use Windows with Arial and Georgia installed. Run these commands from the repository root. The builders use the archived development results and two local browser captures, `demo.png` and `desmond.png`. No model download is needed to rebuild the PDFs.

```powershell
python -m pip install reportlab==4.4.9
python Phase2/build_report.py
python Phase2/build_slides.py
```

The output folder is `NLP2026_Team25_Demo/Phase2/`. Edit the narrative in the two builders. The report uses `report_tables.py` and the slides use `slide_results.py` and `slide_layout.py`. Both use `layout.py`. If you repeat the experiments, check any written examples against the new results.

OpenAI Codex helped design the system, wrote code, ran experiments and browser checks, and drafted the report and progress slides. The report identifies the external research, dataset and pretrained encoder.
