# Scientific Evidence Retrieval with Lexical and Semantic Search

NLP Course Project 2026 · **Track B Demonstration**

Team 25, independent project by **Tianhang Wang**, Student ID **2311601**.

Search 5,183 SciFact abstracts with an English claim. The demo shows keyword search (BM25), semantic search (MiniLM) and reciprocal rank fusion (RRF) side by side. Click a title to compare ranks and inspect the full abstract.

## Current progress

[English midterm report](Phase2/NLP2026_Team25_Demo/Phase2/Team25_Milestone.pdf) · [中文中期报告](Phase2/zh-CN/Team25_Milestone_zh-CN.pdf) · [Run the demo and reproduce the results](Phase2/README.md)

Try **Glial calcium waves** in the demo. Only one word in the five-word claim appears in the relevant paper's title or abstract. BM25 puts that paper at rank 16. MiniLM and fusion put it at rank 2.

![Search for a scientific claim with the relevant paper highlighted in the MiniLM and fusion results](Phase2/demo.png)

| Stage | Status | Available artifacts |
| --- | --- | --- |
| Phase 1 Project Proposal | Complete | English PDF, editable Markdown, PDF generator, regeneration instructions |
| Phase 2 Midterm Milestone | Complete | Retrieval demo, development rankings, experiments and midterm report in English and Chinese |
| Final project | Planned | Held-out evaluation, ACL report, demo recording and contribution statement |

## Phase 1 files

- [Read the English proposal PDF](Phase1/Project_Proposal.pdf)
- [Read or edit the proposal source](Phase1/Proposal.md)
- [PDF generation script](Phase1/build_proposal.py)
- [Regeneration and course submission instructions](Phase1/README.md)

## Regenerate the proposal

Use Python with the PDF-authoring dependencies:

```sh
python -m pip install -r requirements-proposal.txt
python Phase1/build_proposal.py
```

Edit `Phase1/Proposal.md` before rebuilding. The generator replaces `Phase1/Project_Proposal.pdf`. Check page layout after any change; the published PDF was rendered and visually checked page by page.

## Development evaluation

On 200 development queries from the BEIR SciFact training split, fusion placed a relevant paper in the top ten for **169 queries**, compared with 165 for BM25 and 160 for MiniLM. It gained nine hits and lost five relative to BM25. At the original settings, fusion achieved 0.7043 nDCG@10 and 0.8330 Recall@10. The 300 test queries remain reserved for the final evaluation.

## Sources and assistance

The proposal cites the original SciFact, BEIR, BM25, Sentence-BERT and reciprocal rank fusion papers. The implementation uses a frozen external MiniLM encoder. The local code implements the lexical index, fusion, search, evaluation and result inspection.

OpenAI Codex assisted with the proposal, implementation, experiments, browser checks and documents. The individual contribution statement is in the midterm report. Course submission follows the instructor's designated submission location and naming rules.
