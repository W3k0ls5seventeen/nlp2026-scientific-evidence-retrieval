# Scientific Evidence Retrieval with Lexical and Semantic Search

NLP 2026, Track B Demonstration. Team 25, Tianhang Wang (2311601).

## Course submissions

The [Team 25 submission folder](NLP2026_Team25_Demo/) contains the three English PDFs for the first two phases.

| Phase | Document | Length |
| --- | --- | --- |
| 1 | [Project proposal](NLP2026_Team25_Demo/Phase1/Team25_Proposal.pdf) | 2 pages plus references |
| 2 | [Midterm report](NLP2026_Team25_Demo/Phase2/Team25_Milestone.pdf) | 3 pages |
| 2 | [Progress slides](NLP2026_Team25_Demo/Phase2/Team25_Milestone_Slides.pdf) | 5 slides |

The proposal sets out the research questions. The report explains how the system works and evaluates the effect of long abstracts. The talk follows one paper across two searches and asks how many results a reader needs to check.

## Try the demo

[Setup and experiment instructions](Phase2/README.md) cover the Python environment, data and model downloads, and the local web server.

Enter a scientific claim to search 5,183 SciFact abstracts. The demo shows keyword search (BM25), semantic search (MiniLM) and reciprocal rank fusion (RRF) side by side. Click a title to read the abstract and compare its ranks.

In **Glial calcium waves**, only one word in the claim appears in the relevant paper’s title or abstract. BM25 puts the paper at rank 16. MiniLM and fusion put it at rank 2.

![The MiniLM and fusion lists highlight the same SciFact paper in second place](Phase2/demo.png)

## Development results

On 200 development claims, BM25 put a relevant paper first for 117 claims and fusion did so for 114. Within the first ten results, fusion reached 169 claims and BM25 reached 165. For 13 of the 31 claims that fusion missed, one of the two other lists still showed a relevant paper in its top ten.

[Saved rankings and summary metrics](Phase2/results/) support these comparisons. The 300 test queries remain reserved for the final evaluation.

## Project files

- [Proposal source](Phase1/Proposal.md) and [PDF build instructions](Phase1/README.md)
- [Retrieval implementation](Phase2/retrieval.py), [web demo](Phase2/demo.py) and [evaluation](Phase2/evaluate.py)
- [English report builder](Phase2/build_report.py) and [progress slide builder](Phase2/build_slides.py)

The proposal and report cite the underlying methods and external resources. SciFact provides the relevance labels. Sentence Transformers provides the pretrained MiniLM encoder. OpenAI Codex assisted with design, code, experiments, browser checks and written materials. The midterm report describes the individual contribution.
