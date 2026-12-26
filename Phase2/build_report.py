"""Rebuild the English A4 milestone report from the recorded development run."""
from layout import Paper, gray
from report_tables import comparison, examples, windows

p = Paper("Team25_Milestone.pdf", "Scientific Evidence Retrieval with Lexical and Semantic Search")
w = p.w - 84
p.header(1, "Scientific evidence retrieval")
p.text(42, 98, "How do you find a paper when its authors use different words?", 14, "Regular", gray)

y = p.section(134, "One shared word, two very different rankings")
y = p.body(y, "Try the claim <b>“Glial calcium waves influence seizures.”</b> The paper that SciFact marks as relevant refers to <i>astrocytes</i>, a type of glial cell, and uses <i>Ca2+</i> for calcium ions. Of the five words in the claim, only <i>seizures</i> appears exactly in its title or abstract.")
y = p.body(y+7, "A reader who checked the first ten keyword results would miss this paper. BM25 ranks it <b>16th</b>. The semantic search model MiniLM puts it <b>2nd</b>, and it stays there when the system combines the two rankings.")
y = p.screenshot(42, y+13, w, fraction=0.931)
y = p.para(42, y+7, w, "<b>Figure 1.</b> Select <b>Glial calcium waves</b> in the local demo to repeat query 469. The two green rows point to the same paper. Click either title to read the abstract and see which words match the claim.", 9.4, 12.8, gray)

y = p.section(y+15, "What the working demo does")
y = p.body(y, "The demo searches 5,183 titles and abstracts from the BEIR release of SciFact [1, 2]. For any English claim, it shows three lists side by side. The browser and the evaluation script use the same search code.")
y = p.body(y+7, "<b>BM25</b> gives more weight to shared words that are rare in the collection [3]. <b>MiniLM</b> represents the claim and each paper as vectors, then ranks papers by cosine similarity [4]. This lets it find a close match even when the wording differs.")
y = p.body(y+7, "<b>Reciprocal rank fusion (RRF)</b> takes up to 100 papers from each list. Each appearance adds 1 / (60 + rank) to the paper’s score [5]. A paper that ranks reasonably well in both lists can overtake one that ranks high in only one. The demo applies the green SciFact labels after ranking.")
print("English report 1", y)
p.end()

p.header(2, "Fusion adds four hits in 200 searches")
y = p.section(108, "How often does a reader find evidence in the first ten results?")
y = p.body(y, "A search counts as a hit if at least one paper that SciFact marks as relevant appears in the top ten. Fusion scored <b>169 hits in 200 searches (84.5%)</b>. It picked up nine hits that BM25 missed and lost five that BM25 found.")
y = p.table(42, y+13, [66, 59, 75, 73, 68, 87, w-428], comparison(), 27, 9.45, 3, 6)
y = p.para(42, y+7, w, "<b>Table 1.</b> All three methods searched the same collection. The development set contains 200 claims sampled from 809 labeled training queries (seed 42) and 235 relevant claim-paper pairs.", 9.4, 12.8, gray)
y = p.body(y+10, "If two papers are relevant and one appears in the top ten, that is <b>one hit and 50% recall</b>. Recall@10 averages that fraction across claims. nDCG@10 rewards placing relevant papers near the top. MRR@10 averages the score for the first match, with 1 for first place, 0.5 for second, and zero if none appears in the top ten.")
y = p.section(y+15, "Why a second ranking can help or hurt")
y = p.table(42, y+3, [151, 94, 86, 97, w-428], examples(), 25, 9.6)
y = p.body(y+10, "<b>eRNAs.</b> The paper sits just outside the top ten on both lists. Its two ranks earn it 1/73 + 1/72 points, enough to reach eighth place. This was one of three claims where only fusion found a relevant paper in the first ten results.")
y = p.body(y+7, "<b>DESMOND.</b> The exact program name appears in the paper’s title. BM25 ranks it fifth, but MiniLM places it 40th. Fusion drops it to 13th. Here, knowing the program name makes keyword search a good starting point.")
y = p.section(y+15, "How much longer does fusion take?")
y = p.body(y, "Running both searches and merging the lists took a median of <b>16.87 ms</b> on an Intel Core i9-13980HX CPU, about 11 ms longer than BM25 alone. The 95th percentile (P95) was 21.94 ms. Timing began after five warm-up queries and excludes indexing and browser rendering.")
y = p.section(y+15, "How consistent was the gain?")
y = p.body(y, "Compared with BM25, fusion improved nDCG@10 for <b>40 claims</b>, hurt it for 27 and tied for 133. The average gain was 0.0151. The 95% confidence interval for the difference includes zero (-0.0136 to +0.0451, 1,000 paired bootstrap samples), so the lead could disappear on fresh queries.")
print("English report 2", y)
p.end()

p.header(3, "What gets lost in long abstracts?")
y = p.section(108, "Can the last paragraph change the ranking?")
y = p.body(y, "MiniLM can read 256 tokens at a time, including two special tokens. For <b>3,681 of the 5,183 papers (71.0%)</b>, the title and abstract exceed that limit. A paper can spend most of that space on background and methods before it reports a single result.")
y = p.body(y+7, "Query 18 asks about cancer stage at diagnosis. The relevant abstract starts with Medicare policy and reports the proportions of early diagnoses much later. What if MiniLM could also read the ending? I compared the claim with the first 254 tokens and then the last 254 tokens of each long document. I kept the higher similarity score.")
y = p.table(42, y+13, [147, 93, 97, 88, w-425], windows(), 26, 9.4, 2, 6)
y = p.para(42, y+7, w, "<b>Table 2.</b> Both metrics cover the top ten results for the same 200 claims. The BM25 ranking and fusion settings stayed fixed.", 9.4, 12.8, gray)
y = p.body(y+9, "For query 18, the paper moved from <b>44th to 15th</b> in MiniLM and <b>14th to 7th</b> in fusion. Across all claims, fusion’s nDCG@10 rose for 16, fell for 10 and stayed the same for 174. Reading both ends still leaves a gap in the middle of 466 papers.")
y = p.section(y+14, "Changes to the proposal")
y = p.body(y, "The proposal called for counting how often MiniLM cuts off an abstract. With seven in ten papers over the limit, I also tested how often the missing lines changed the ranking. The demo keeps the original MiniLM input so readers can reproduce Table 1. It uses Python’s built-in HTTP server, which removes the need to install Streamlit.")
y = p.section(y+14, "Next steps")
y = p.body(y, "Of six settings tested with the original window, a fusion constant of 20 and 100 candidates per list gave the best development nDCG@10 (0.7199). I will freeze those settings, select 20 cases before seeing the results, then compare all three methods on the 300 held-out queries. I will use the cases to examine wording and number mismatches and record a walkthrough of the demo.")
y = p.section(y+14, "Individual contribution and AI assistance")
y = p.body(y, "I am the sole member of Team 25. I set the project scope and directed the milestone work. OpenAI Codex helped design the system, wrote the code, ran the experiments and browser checks, and drafted this report. SciFact supplied the relevance labels and Sentence Transformers supplied the pretrained encoder.")
y = p.section(y+14, "References")
for label,url in [
 ("[1] Wadden et al. (2020). Fact or Fiction: Verifying Scientific Claims. EMNLP.","https://aclanthology.org/2020.emnlp-main.609/"),
 ("[2] Thakur et al. (2021). BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models.","https://openreview.net/forum?id=wCu6T5xFjeJ"),
 ("[3] Robertson and Zaragoza (2009). The Probabilistic Relevance Framework: BM25 and Beyond.","https://doi.org/10.1561/1500000019"),
 ("[4] Sentence Transformers. all-MiniLM-L6-v2. Model card and weights, revision 1110a243.","https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2"),
 ("[5] Cormack et al. (2009). Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR.","https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/")]:
    y=p.para(42,y,w,f'<link href="{url}">{label}</link>',8.7,11.55,gray,limit=792)
print("Report page 3 ends at",y)
p.end()
p.save()
