"""Rebuild the Chinese Phase 2 report on Windows with the same data as the English edition."""
import re

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from layout import BASE, Paper, fontdir, gray, ink, teal
from report_tables import comparison, examples, windows

OUT_ZH = BASE / "zh-CN"
for name, path in (("YaHei", "msyh.ttc"), ("YaHeiBold", "msyhbd.ttc")):
    pdfmetrics.registerFont(TTFont(name, str(fontdir / path), subfontIndex=0))


def lines(text, width, size):
    """Break between Chinese characters, keeping English terms and numbers together."""
    tokens = re.findall(
        r"\[[+-]?[0-9.]+, [+-]?[0-9.]+\]|\[[0-9, ]+\]|[+-]?\d+(?:[.,]\d+)*(?:%| (?:ms|MiB|s))?|"
        r"[A-Za-z0-9]+(?:[@.\-][A-Za-z0-9]+)*|.", text
    )
    segments = []
    for word in tokens:
        if segments and (word in "，。？、！；：）》”】］" or segments[-1][-1] in "（《“【［"):
            segments[-1] += word
        else:
            segments.append(word)
    rows, line = [], ""
    for seg in segments:
        if pdfmetrics.stringWidth((line + seg).rstrip(), "YaHei", size) > width:
            rows.append(line.rstrip())
            line = ""
        line = (line + seg).lstrip()
    if line.strip():
        rows.append(line.rstrip())
    return rows


class ChinesePaper(Paper):
    def __init__(self, name, title, size=A4):
        OUT_ZH.mkdir(exist_ok=True)
        self.w, self.h = size
        self.c = Canvas(str(OUT_ZH / name), pagesize=size, lang="zh-CN")
        self.c.setTitle(title)
        self.c.setAuthor("Tianhang Wang")
        self.c.setSubject("自然语言处理课程项目 2026 / 第 25 组 / Track B 技术演示")

    def text(self, x, y, s, sz=10, font="Regular", color=ink, right=False, maxw=None):
        face = {"Regular": "YaHei", "Bold": "YaHeiBold", "English": "Regular"}[font]
        missing = set(map(ord, s)) - pdfmetrics.getFont(face).face.charWidths.keys()
        if missing:
            raise ValueError("Missing glyphs in " + face + ": " + "".join(map(chr, missing)))
        super().text(x, y, s, sz, face, color, right, maxw)

    def para(self, x, y, w, s, sz=10.6, line=17.4, color=ink, limit=787):
        for row in lines(s, w, sz):
            self.text(x, y, row, sz, "Regular", color, maxw=w)
            y += line
        if y > limit:
            raise ValueError((s[:22], y, limit))
        return y

    def body(self, y, s):
        return self.para(42, y, self.w-84, s)

    def header(self, n, title):
        self.text(42, 25, "自然语言处理 2026    /    Track B 技术演示    /    中期报告", 9, "Bold", teal)
        self.text(self.w-42, 25, "第 25 组    /    2026 年 12 月 16 日", 9, "Bold", gray, True)
        self.line(42, 46, self.w-84)
        self.text(42, 58, title, 23, "Bold", maxw=self.w-84)
        self.line(42, self.h-45, self.w-84)
        self.text(42, self.h-33, "Tianhang Wang    /    2311601", 9, "Regular", gray)
        self.text(self.w-42, self.h-33, f"科学文献证据检索      {n} / 3", 9, "Regular", gray, True)

    def section(self, y, s):
        self.text(42, y, s, 13.5, "Bold", teal)
        return y+24

    def caption(self, y, s):
        return self.para(42, y, self.w-84, s, 9.25, 14.5, gray)


def report():
    p = ChinesePaper("Team25_Milestone_zh-CN.pdf", "科学文献证据检索 | 中文中期报告")
    w = p.w - 84
    p.header(1, "科学文献证据检索")
    p.text(42, 96, "论文用词和搜索词不一样，怎么找到它？", 13.8, "Regular", gray)
    y = p.section(130, "同一篇论文，为什么会从第 16 位升到第 2 位？")
    y = p.body(y, "试着用图 1 中的英文句子搜索“胶质细胞钙波会影响癫痫发作”。SciFact 标注的相关论文写的是一种具体的胶质细胞（astrocytes，星形胶质细胞），用 Ca2+ 表示钙离子。五个英文查询词里，只有 seizures 原样出现在标题或摘要里。")
    y = p.body(y+7, "如果只看前十条结果，用关键词搜索就会错过这篇论文。BM25 把它排在第 16 位，语义检索模型 MiniLM 把它排在第 2 位。把两份排名合在一起，它仍排第 2。")
    y = p.screenshot(42, y+13, w, fraction=0.931)
    y = p.caption(y+7, "图 1　在演示页面选择 Glial calcium waves 就能重现查询 469。中间和右边的绿色行指向同一篇论文。点开标题，就能读到完整摘要，看到哪些词和查询重合。")
    y = p.section(y+14, "三份排名是怎么来的？")
    y = p.body(y, "本地演示系统收录了 BEIR 版 SciFact 的 5,183 篇论文 [1, 2]。输入一句英文论断，就能并排查看三种方法的检索结果。网页和批量评测共用一套检索代码。")
    y = p.body(y+7, "BM25 查找论文标题和摘要里出现的查询词。一个词在文献库里越少见，匹配时权重就越高 [3]。MiniLM 把查询和论文分别转成向量，按余弦相似度排序 [4]，用词不同也有机会排在前面。")
    y = p.body(y+7, "倒数排名融合（RRF）从两份列表中各取前 100 篇。论文每上榜一次，就得到 1 / (60 + 排名) 分 [5]。两边排名都不错的论文，可能超过只在一边靠前的论文。排完名，网页才用绿色标出相关论文。")
    print("Chinese report 1", y)
    p.end()

    p.header(2, "200 次搜索，融合比关键词多命中 4 次")
    y = p.section(108, "只看前十条，能找到相关论文吗？")
    y = p.body(y, "前十条结果里只要有一篇 SciFact 标注的相关论文，这次搜索就算命中。200 次搜索中，融合检索命中 169 次（84.5%）。它命中了 BM25 漏掉的 9 条查询，也漏掉了 BM25 命中的 5 条。")
    y = p.table(42, y+13, [62, 57, 75, 75, 68, 90, w-427], comparison(True), 27, 9.4, 3, 6)
    y = p.caption(y+8, "表 1　三种方法检索同一批论文。从训练集的 809 条已标注查询中随机抽取 200 条作为开发集（随机种子为 42），共得到 235 对相关的查询和论文。")
    y = p.body(y+10, "假设一条查询有两篇相关论文，前十名里只找到一篇。这算一次命中，召回率是 50%。Recall@10 是各条查询的平均召回率。nDCG@10 还考虑了顺序，相关论文越靠前，得分越高。MRR@10 只看第一篇相关论文，排第一得 1 分，排第二得 0.5 分，前十名都没有就得 0 分，再对所有查询取平均。")
    y = p.section(y+15, "为什么有的论文挤进了前十，有的却掉了出去？")
    y = p.table(42, y+2, [144, 94, 89, 101, w-428], examples(True), 26, 9.5)
    y = p.body(y+11, "查 eRNAs 时，两种方法都把相关论文排在前十名之外，离第十名只差两三位。这篇论文从两份排名中分别得到 1/73 和 1/72 分，加起来就排到了第 8 位。开发集中有 3 条查询只有融合检索命中，这就是其中一条。")
    y = p.body(y+7, "查 DESMOND 时，项目名就写在论文标题里。BM25 把它排在第 5 位，MiniLM 却把它排在第 40 位，融合后它降到了第 13 位。知道项目名的读者，直接看关键词列表更容易找到这篇论文。")
    y = p.section(y+15, "多花了多少时间？")
    y = p.body(y, "在 i9-13980HX 处理器上，融合检索的耗时中位数是 16.87 毫秒，比 BM25 多约 11 毫秒。95% 的查询在 21.94 毫秒内完成（P95）。预热 5 次后开始计时，建索引和页面渲染不计入。")
    y = p.section(y+13, "排名改善有多稳定？")
    y = p.body(y, "与 BM25 相比，融合检索的 nDCG@10 在 40 条查询上提高，27 条下降，133 条持平，平均高出 0.0151。经过 1,000 次配对自助重采样，差值的 95% 置信区间为 -0.0136 至 +0.0451，包含 0。换一批查询后，这点优势可能会消失。")
    print("Chinese report 2", y)
    p.end()

    p.header(3, "长摘要的后半段藏着什么？")
    y = p.section(108, "多读一段，排名会变吗？")
    y = p.body(y, "MiniLM 一次最多读 256 个词元，其中两个位置留给特殊符号。5,183 篇论文中，有 3,681 篇的标题和摘要加起来超过了这个上限，占 71.0%。有些摘要刚介绍完研究背景和方法，模型就用完了这 256 个位置。")
    y = p.body(y+7, "比如查询 18 关注癌症患者确诊时的分期。相关摘要开头在讲医保政策，到了后半段才给出早期确诊的比例。于是我用同一批查询做了个对照实验。对每篇长文档，分别取开头和结尾的 254 个词元与查询比较，保留较高的相似度。")
    y = p.table(42, y+12, [125, 100, 105, 90, w-420], windows(True), 26, 9.35, 2, 6)
    y = p.caption(y+7, "表 2　两项指标都只看前十名。两次实验使用相同的 200 条查询，BM25 排名和融合参数保持不变。")
    y = p.body(y+9, "再看查询 18，那篇论文在 MiniLM 中从第 44 位升到第 15 位，在融合结果中从第 14 位升到第 7 位，这下看前十条就能找到它。全部查询中，融合检索的 nDCG@10 有 16 条提高，10 条下降，174 条持平。即使首尾都读，仍有 466 篇文档的中间部分没能覆盖。")
    y = p.section(y+14, "和原计划相比，改了什么？")
    y = p.body(y, "起初只打算统计多少摘要会被截断。看到比例超过七成后，又加做了上面的对照实验。为方便复现表 1，演示中的 MiniLM 仍只读长文档的开头。网页改用 Python 自带的 HTTP 服务，省去了安装 Streamlit 的步骤。")
    y = p.section(y+14, "下一步工作")
    y = p.body(y, "沿用只读开头的方案，把融合公式中的常数从 60 改成 20，每路仍取前 100 篇，开发集 nDCG@10 达到 0.7199，在六组参数中最高。接下来我会固定这组参数，先从预留的 300 条测试查询中选出 20 条用于案例分析，再用全部 300 条比较三种方法。我会重点检查措辞变化和数字差异对排名的影响，并录制演示视频。")
    y = p.section(y+14, "个人贡献与 AI 辅助说明")
    y = p.body(y, "我是第 25 组的唯一成员，负责确定项目范围和安排中期工作。OpenAI Codex 协助设计系统，编写代码，运行实验和浏览器测试，并起草本报告。SciFact 提供标注，Sentence Transformers 提供编码器。")
    y = p.section(y+14, "参考文献")
    refs = [
        ("[1] Wadden et al. (2020). Fact or Fiction: Verifying Scientific Claims. EMNLP.",
         "https://aclanthology.org/2020.emnlp-main.609/"),
        ("[2] Thakur et al. (2021). BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models.",
         "https://openreview.net/forum?id=wCu6T5xFjeJ"),
        ("[3] Robertson and Zaragoza (2009). The Probabilistic Relevance Framework: BM25 and Beyond.",
         "https://doi.org/10.1561/1500000019"),
        ("[4] Sentence Transformers. all-MiniLM-L6-v2. Model card and weights, revision 1110a243.",
         "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2"),
        ("[5] Cormack et al. (2009). Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. SIGIR.",
         "https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/")
    ]
    for ref, url in refs:
        p.text(42, y, ref, 8.7, "English", gray, maxw=w)
        p.c.linkURL(url, (42, p.h-y-11, 42+pdfmetrics.stringWidth(ref, "Regular", 8.7), p.h-y))
        y += 12.8
    print("Report 3", y)
    if y > 791:
        raise ValueError("References extend past the page body")
    p.end()
    p.save()


if __name__ == "__main__":
    report()
