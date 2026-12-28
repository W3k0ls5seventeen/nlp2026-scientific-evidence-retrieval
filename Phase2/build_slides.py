"""Build the English progress slides from the saved SciFact development run."""
from layout import Paper, teal, ink, gray
from slide_results import summarize
from slide_layout import SIZE, opening, heading, detail, score_table, hit_plot, conclusion


def build():
    data = summarize()
    ex = data["examples"]
    counts = data["counts"]
    assert ex["1156"]["ranks"] == [5, 40, 13] and ex["1158"]["ranks"] == [1, 77, 5]
    s = Paper("Team25_Milestone_Slides.pdf", "Scientific evidence retrieval | Midterm progress", SIZE)
    opening(s, "NLP 2026     /     TRACK B DEMONSTRATION     /     MIDTERM PROGRESS",
            "Scientific evidence retrieval",
            ["If you only read the first result,",
             "which search method should you use?"],
            "Tianhang Wang     /     2311601     /     Team 25", "16 December 2026")

    heading(s, 2, "Where did the DESMOND paper go?",
            "Did most DESMOND participants lose substantial weight? Open the fifth BM25 result",
            "Team 25 local demo, BEIR SciFact query 1156 (paraphrased). The index covers 5,183 papers.")
    detail(s)
    s.text(46, 403, "Only the keyword list shows this paper in the top ten", 22, "Bold", teal, maxw=868)
    s.text(46, 441, "Semantic search (MiniLM) ranks it 40th. Reciprocal rank fusion (RRF) combines the lists and ranks it 13th.",
           17.5, "Regular", ink, maxw=868)
    s.end()

    heading(s, 3, "A higher score, but a lower rank?",
            "SciFact links both DESMOND claims to the same paper",
            "Team 25, BEIR SciFact queries 1158 and 1156, paper 12584053. RRF uses c = 60 and up to 100 papers per list.")
    score_table(s, ["Claim topic", "Paper’s RRF score", "10th paper’s score", "Paper’s rank"],
                ["Lifestyle outcomes", "Weight loss"], ex)
    s.text(46, 341, "The tenth paper sets the cutoff", 23, "Bold", teal, maxw=868)
    s.para(46, 385, 838,
           "The DESMOND paper scores higher on weight loss, but twelve other papers score even higher. "
           "The fusion column shows only ten, so the paper drops out of view.", 20, 28, ink, limit=473)
    s.end()

    heading(s, 4, "Which method leads after one result? After ten?",
            "A hit means the reader finds at least one paper that SciFact marks as relevant",
            "Team 25, 200 BEIR SciFact development claims. Each claim counts at most once for each method and cutoff.")
    hit_plot(s, counts, "Number of results read per search", "Searches with a hit out of 200")
    for y, k, label in [(148, 1, "First result only"), (295, 10, "First ten results")]:
        s.text(681, y, label, 19, "Bold", ink, maxw=233)
        leader, other = ("BM25", "RRF") if k == 1 else ("RRF", "BM25")
        a, b = (counts[m][k-1] for m in (leader, other))
        s.para(681, y+38, 233, f"<b>{leader}</b> has {a} hits.<br/>{other} has {b}.",
               18.5, 25, gray, limit=y+122)
    s.end()

    missed = data["missed"]
    a, b = data["found_by_bm25"], data["found_by_minilm"]
    remaining = data["still_missing"]
    assert a+b+remaining == missed == 200-counts["RRF"][-1]
    heading(s, 5, "Why keep all three lists on screen?",
            f"For {missed} of 200 claims, fusion returned no relevant paper in the top ten",
            "Team 25, SciFact development rankings. OpenAI Codex assisted with code, experiments and slide preparation.")
    conclusion(s, f"{a+b} of {missed}", ["had a relevant paper", "in one of the other lists"],
               [f"Only BM25 found a match for {a} of those claims.",
                f"Only MiniLM found one for {b} others."],
               [f"For the remaining {remaining} claims, all three methods",
                "missed the relevant papers in their top ten."],
               "Next test on 300 new claims",
               ["I’ll fix the settings before testing whether BM25 still leads on the first result.",
                "I’ll pick 20 cases in advance to see when different wording or numbers change the ranking."])


if __name__ == "__main__":
    build()
