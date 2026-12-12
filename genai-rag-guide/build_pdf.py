"""Builds 'GenAI, RAG & Agentic AI - Architecture Guide and 33 Decision Questions' PDF.

Run:  python3 build_pdf.py   (needs reportlab and the DejaVu fonts)
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
    Table, TableStyle, KeepTogether, CondPageBreak,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "GenAI_RAG_Agentic_AI_Guide.pdf")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DV-B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVM", os.path.join(FONT_DIR, "DejaVuSansMono.ttf")))
addMapping("DV", 0, 0, "DV")
addMapping("DV", 1, 0, "DV-B")
addMapping("DV", 0, 1, "DV")
addMapping("DV", 1, 1, "DV-B")

# ---------- palette ----------
INK = colors.HexColor("#1F2933")
MUTED = colors.HexColor("#52606D")
ACCENT = colors.HexColor("#2F5D8A")
ACCENT_LIGHT = colors.HexColor("#E8F0F8")
GREEN_LIGHT = colors.HexColor("#EAF5EE")
GREEN = colors.HexColor("#2E7D4F")
AMBER_LIGHT = colors.HexColor("#FDF5E6")
AMBER = colors.HexColor("#9A6A12")
RULE = colors.HexColor("#CBD2D9")

# ---------- styles ----------
S = {
    "title": ParagraphStyle("title", fontName="DV-B", fontSize=26, leading=32, textColor=INK, alignment=TA_CENTER),
    "subtitle": ParagraphStyle("subtitle", fontName="DV", fontSize=13, leading=18, textColor=MUTED, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", fontName="DV-B", fontSize=18, leading=23, textColor=ACCENT, spaceBefore=6, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DV-B", fontSize=13, leading=17, textColor=INK, spaceBefore=10, spaceAfter=5),
    "body": ParagraphStyle("body", fontName="DV", fontSize=9.6, leading=14, textColor=INK, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="DV", fontSize=9.6, leading=13.5, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=2),
    "q": ParagraphStyle("q", fontName="DV-B", fontSize=11.2, leading=15, textColor=INK),
    "qnum": ParagraphStyle("qnum", fontName="DV-B", fontSize=11.2, leading=15, textColor=colors.white, alignment=TA_CENTER),
    "label": ParagraphStyle("label", fontName="DV-B", fontSize=8.4, leading=11, textColor=ACCENT, spaceBefore=4, spaceAfter=1),
    "box": ParagraphStyle("box", fontName="DV", fontSize=9.2, leading=13, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="DV", fontSize=8.4, leading=11, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="DV-B", fontSize=8.4, leading=11, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="DV-B", fontSize=8.4, leading=11, textColor=colors.white),
    "node": ParagraphStyle("node", fontName="DV", fontSize=8.2, leading=10.5, textColor=INK, alignment=TA_CENTER),
    "arrow": ParagraphStyle("arrow", fontName="DV-B", fontSize=12, leading=12, textColor=ACCENT, alignment=TA_CENTER),
    "toc": ParagraphStyle("toc", fontName="DV", fontSize=10, leading=15, textColor=INK),
    "small": ParagraphStyle("small", fontName="DV", fontSize=8, leading=11, textColor=MUTED),
}

W = A4[0] - 36 * mm  # usable width


def P(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]


def callout(title, body_flowables, bg, fg):
    inner = [Paragraph(f"<font color='{fg.hexval()}'><b>{title}</b></font>", S["box"]), Spacer(1, 3)] + body_flowables
    t = Table([[inner]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, fg),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def grid(rows, widths, header=True):
    data = []
    for i, r in enumerate(rows):
        st = "cellh" if (header and i == 0) else "cell"
        data.append([Paragraph(c, S["cellb"] if (j == 0 and i > 0) else S[st]) for j, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), ACCENT)]
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F7FA")))
    t.setStyle(TableStyle(style))
    return t


def flow(nodes, fill=ACCENT_LIGHT):
    """Horizontal box-and-arrow diagram."""
    n = len(nodes)
    arrow_w = 7 * mm
    box_w = (W - arrow_w * (n - 1)) / n
    row, widths = [], []
    for i, label in enumerate(nodes):
        row.append(Paragraph(label, S["node"]))
        widths.append(box_w)
        if i < n - 1:
            row.append(Paragraph("→", S["arrow"]))
            widths.append(arrow_w)
    t = Table([row], colWidths=widths, rowHeights=[17 * mm])
    style = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    for i in range(0, len(row), 2):
        style += [("BACKGROUND", (i, 0), (i, 0), fill), ("BOX", (i, 0), (i, 0), 0.6, ACCENT)]
    t.setStyle(TableStyle(style))
    return t


# =====================================================================
#  PART 1 - CONCEPTS
# =====================================================================

def part_concepts():
    s = []
    s.append(P("Part 1 — How the pieces fit together", "h1"))

    s.append(P("1.1 What a Large Language Model (LLM) actually does", "h2"))
    s.append(P(
        "An LLM is a neural network (a <b>transformer</b>) trained on very large amounts of text to predict the next "
        "<b>token</b> (a word piece). Everything it seems to “know” is stored as statistical patterns in its weights, "
        "frozen at its training cut-off. Three consequences matter for anyone building data platforms:"))
    s += bullets([
        "<b>It has no access to your data.</b> Your data dictionary, DQ rules, lineage and incident history were never in its "
        "training set. Anything company-specific must be given to it at question time.",
        "<b>It produces plausible text, not verified facts.</b> When it lacks information it can still produce a fluent, confident "
        "answer — a <b>hallucination</b>.",
        "<b>It works inside a context window.</b> The prompt + supplied documents + answer must fit in a fixed token budget, and "
        "every token costs money and latency.",
    ])
    s.append(P(
        "<b>Generative AI (GenAI)</b> is the umbrella term for models that generate content (text, code, images). "
        "<b>RAG</b> and <b>Agentic AI</b> are two architectural patterns built <i>around</i> an LLM to fix its limitations."))

    s.append(P("1.2 Retrieval-Augmented Generation (RAG)", "h2"))
    s.append(P(
        "RAG = “look it up first, then answer”. Instead of relying on the model’s memory, you retrieve the relevant pieces "
        "of <i>your</i> documents and put them in the prompt, instructing the model to answer only from them. "
        "A RAG system has two pipelines:"))
    s.append(P("<b>A. Ingestion (offline / batch) — building the knowledge base</b>", "body"))
    s.append(flow(["Sources<br/>(Confluence, PDFs, catalog, SQL, tickets)",
                   "Parse &amp; clean<br/>(extract text, tables, dedupe)",
                   "Chunk<br/>(split into passages + metadata)",
                   "Embed<br/>(text → vector)",
                   "Index<br/>(vector DB + keyword index)"]))
    s.append(Spacer(1, 6))
    s.append(P("<b>B. Query (online / real time) — answering a question</b>", "body"))
    s.append(flow(["User question",
                   "Query rewrite<br/>(optional)",
                   "Retrieve<br/>(hybrid search, top-k)",
                   "Re-rank<br/>(keep best 3–8)",
                   "Prompt + LLM<br/>(grounded answer)",
                   "Answer + citations<br/>(+ guardrails)"], fill=GREEN_LIGHT))
    s.append(Spacer(1, 6))
    s.append(P("Key components and what each one is responsible for:"))
    s.append(grid([
        ["Component", "What it does", "Typical choices"],
        ["Loader / parser", "Turns raw files into clean text + structure (headings, tables).", "Unstructured, Apache Tika, PDF parsers, custom connectors"],
        ["Chunker", "Splits documents into retrievable units with metadata.", "Recursive, structure-aware, semantic chunking"],
        ["Embedding model", "Maps text to a vector so similar meanings are close together.", "Hosted embedding APIs or open models (e.g. BGE, E5, GTE families)"],
        ["Vector store", "Stores vectors + metadata; does fast approximate nearest-neighbour search.", "pgvector, OpenSearch/Elastic, Qdrant, Weaviate, Milvus, Pinecone"],
        ["Retriever", "Finds candidate chunks (dense, sparse/BM25 or hybrid) with metadata filters.", "Hybrid search + filters (domain, date, access level)"],
        ["Re-ranker", "Re-scores candidates precisely with a cross-encoder.", "Cross-encoder rerankers, hosted rerank APIs"],
        ["Generator (LLM)", "Writes the answer using only the supplied context.", "Hosted frontier models or self-hosted open-weight models"],
        ["Guardrails / eval", "Checks safety, PII, faithfulness; measures quality over time.", "Policy filters, RAGAS-style metrics, tracing tools"],
    ], [30 * mm, 75 * mm, W - 105 * mm]))

    s.append(CondPageBreak(60 * mm))
    s.append(P("1.3 Agentic AI", "h2"))
    s.append(P(
        "A RAG pipeline is a fixed sequence: retrieve, then answer. An <b>agent</b> lets the LLM decide <i>what to do next</i>. "
        "It runs in a loop: reason about the goal, choose a <b>tool</b> (run SQL, call the DQ rules API, search the docs, "
        "open a ticket), observe the result, and repeat until the goal is reached or a limit is hit."))
    s.append(flow(["Goal<br/>(“Why did the orders table fail completeness?”)",
                   "Plan / reason<br/>(LLM)",
                   "Act<br/>(call a tool: SQL, lineage API, RAG search)",
                   "Observe<br/>(tool result)",
                   "Done? → answer / human approval<br/>else loop"], fill=AMBER_LIGHT))
    s.append(Spacer(1, 6))
    s.append(P("The building blocks of an agent:"))
    s += bullets([
        "<b>Model</b> — the reasoning engine that picks actions.",
        "<b>Tools</b> — functions with a name, description and typed input schema (function calling / MCP servers). "
        "Retrieval itself becomes one tool, which is called <b>agentic RAG</b>.",
        "<b>Memory</b> — short-term (the running conversation and tool results) and long-term (stored facts, past incidents).",
        "<b>Orchestration</b> — the control loop, step limits, retries, and how multiple agents hand work to each other.",
        "<b>Guardrails</b> — permissions per tool, read-only by default, human approval before any write action, audit log.",
    ])

    s.append(P("1.4 The maturity ladder — pick the lowest rung that solves the problem", "h2"))
    s.append(grid([
        ["Level", "Pattern", "Use it when", "Data-quality example"],
        ["1", "Prompt only", "Task needs only general knowledge or the data fits in the prompt.", "“Explain what a uniqueness check is.”"],
        ["2", "RAG", "Answers depend on your private, changing documents.", "“What is the completeness threshold for the customer domain?”"],
        ["3", "Workflow (chained LLM calls)", "Steps are known in advance and always the same.", "Generate DQ rule from a column profile → validate → store."],
        ["4", "Single agent with tools", "Steps depend on intermediate results.", "Investigate a failed check: query data, inspect lineage, summarise root cause."],
        ["5", "Multi-agent", "Distinct specialisms, separate permissions, or parallel work.", "Profiler agent + rule-author agent + remediation agent with approval gates."],
    ], [15 * mm, 32 * mm, 60 * mm, W - 107 * mm]))
    s.append(Spacer(1, 6))
    s.append(callout("Rule of thumb", [P(
        "Every rung up adds cost, latency, unpredictability and testing effort. Interviewers and architects reward the "
        "answer “I would start with X because it is the simplest thing that meets the requirement, and move to Y if we see Z.”",
        "box")], ACCENT_LIGHT, ACCENT))
    return s


# =====================================================================
#  PART 2 - QUESTIONS
# =====================================================================
# Each question: (section, question, short answer, [reasoning bullets], DQ angle or None)

QUESTIONS = [
    # ------------------------------------------------------------- A
    ("A. Choosing the approach",
     "Your stakeholders want an assistant that answers questions about the company’s data quality rules and policies. "
     "Would you use prompt engineering, RAG or fine-tuning? Why?",
     "RAG. The knowledge is private, changes often and must be cited; RAG handles all three. Fine-tuning is for changing "
     "<i>behaviour or style</i>, not for adding facts.",
     ["<b>Prompt only</b> fails: the model has never seen your rules, and they will not fit in one prompt.",
      "<b>Fine-tuning</b> bakes facts into weights: every rule change means retraining, you cannot cite a source, "
      "you cannot enforce per-user access, and the model can still hallucinate.",
      "<b>RAG</b> updates by re-indexing a document (minutes), returns citations for auditability, and respects access "
      "controls through metadata filters.",
      "Fine-tuning becomes useful <i>later</i> for format (e.g. always output a valid rule in your DSL) or for a small, cheap model "
      "on a narrow task — often combined with RAG, not instead of it."],
     "In regulated data governance, “where did this answer come from?” is a hard requirement. Citations make RAG the default."),

    ("A. Choosing the approach",
     "Context windows now hold hundreds of thousands of tokens. Why not just paste all the documentation into the prompt "
     "instead of building RAG?",
     "Long context is a good tool for small, bounded corpora; RAG wins when the corpus is large, changing, access-controlled "
     "or cost-sensitive.",
     ["<b>Cost and latency</b> scale with input tokens on every question; retrieval sends only the few relevant passages.",
      "<b>Quality</b>: models attend less reliably to facts buried in the middle of very long inputs (“lost in the middle”).",
      "<b>Scale</b>: an enterprise catalog with thousands of tables never fits, however large the window.",
      "<b>Security</b>: with RAG you filter what each user may see <i>before</i> the model sees it.",
      "<b>When long context wins</b>: one contract, one schema file, one incident report — load it whole and skip chunking errors. "
      "Prompt caching makes repeated use of the same large document cheaper."],
     "A pragmatic hybrid: retrieve the right <i>documents</i>, then pass those documents whole rather than tiny chunks."),

    ("A. Choosing the approach",
     "Should your data-quality platform use a hosted proprietary model (via API) or a self-hosted open-weight model?",
     "Start with a hosted model to prove value fast, unless data-residency or policy forbids it; design an abstraction layer "
     "so the model can be swapped.",
     ["<b>Hosted</b>: best reasoning quality, no GPU operations, fast to start; concerns are data leaving the boundary "
      "(mitigated by enterprise agreements, regional endpoints, zero-retention), per-token cost and vendor dependency.",
      "<b>Self-hosted open-weight</b>: full data control, predictable cost at high volume, can fine-tune freely; costs are GPU "
      "capacity, MLOps skills, upgrades, and usually lower quality on hard reasoning.",
      "Decision drivers: data classification of what goes in prompts, volume (tokens/day), latency target, team skills, "
      "and required quality on your evaluation set.",
      "Use a gateway (one internal API) with logging, so you can route by task and change providers without rewriting apps."],
     "Prompts may contain sample rows. Mask or tokenise PII before it reaches any model, hosted or not."),

    ("A. Choosing the approach",
     "One large model or several smaller ones? How do you choose model size?",
     "Use the smallest model that passes your evaluation set for each task, and route: small models for simple, high-volume "
     "steps; a large model for complex reasoning.",
     ["Classification, extraction, query rewriting and routing are often handled well by small, fast models.",
      "Multi-step diagnosis, planning in agents, and writing nuanced explanations benefit from frontier models.",
      "A <b>router</b> (rules or a small classifier) sends each request to the right model — typically large savings in cost "
      "and latency with little quality loss.",
      "Decide with data: run the same evaluation set through 2–3 candidates and compare quality, p95 latency and cost per 1,000 requests."],
     None),

    ("A. Choosing the approach",
     "A colleague proposes using an LLM to validate every row of a daily 50-million-row table. What do you say?",
     "No — row-level validation is a deterministic job for SQL / rule engines (Great Expectations, Soda, dbt tests, Deequ). "
     "Use the LLM <i>around</i> the rules, not as the rule engine.",
     ["LLMs are non-deterministic, slow and expensive per call; DQ checks must be repeatable, auditable and cheap.",
      "Where GenAI adds real value in DQ: <b>suggesting rules</b> from column profiles and documentation, <b>explaining</b> "
      "failures in plain language, <b>root-cause investigation</b> through lineage, <b>classifying</b> free-text fields, "
      "<b>matching</b> fuzzy entities, and <b>generating</b> the SQL for a check that a human then approves.",
      "Pattern: LLM proposes → deterministic engine executes → human approves changes."],
     "This is one of the most important judgment calls for a DQ engineer: use the LLM where judgment and language are needed, "
     "and deterministic code where correctness must be guaranteed."),

    ("A. Choosing the approach",
     "Why do LLMs hallucinate, and does RAG eliminate it?",
     "They hallucinate because they generate the most probable continuation, not a verified fact. RAG reduces hallucination "
     "but does not eliminate it.",
     ["RAG fails in two places: <b>retrieval failure</b> (the right passage was not found, so the model improvises) and "
      "<b>generation failure</b> (the passage was there but the model ignored, mixed or over-extended it).",
      "Mitigations: instruct “answer only from the context; otherwise say you don’t know”; require citations per claim; "
      "lower temperature; check faithfulness automatically; show sources to users.",
      "Measure both stages separately (see Q22) so you know which one to fix."],
     None),

    # ------------------------------------------------------------- B
    ("B. Ingestion & chunking",
     "Which chunking strategy would you choose for a knowledge base of DQ policies, runbooks and data dictionaries? Why?",
     "Structure-aware chunking (split on headings, sections, list items and table rows), with a recursive character splitter "
     "as fallback for long sections.",
     ["<b>Fixed-size</b> (e.g. every 500 tokens): simple, but cuts rules mid-sentence and separates a rule from its threshold.",
      "<b>Recursive</b>: splits on paragraphs → sentences → words until under the size limit; a strong general default.",
      "<b>Structure-aware</b>: keeps one policy section, one runbook step or one column definition together — matching how "
      "people ask questions.",
      "<b>Semantic</b>: splits where embedding similarity drops; better topic coherence but costlier to compute and harder to debug.",
      "Add the document title and section path to each chunk (“Customer Domain › Completeness › Thresholds”) — this "
      "<b>contextual header</b> greatly improves retrieval."],
     "For a data dictionary, one chunk per column (name, type, definition, owner, allowed values, DQ rules) works better than any generic splitter."),

    ("B. Ingestion & chunking",
     "How do you decide chunk size and overlap?",
     "Begin around 300–800 tokens with 10–20% overlap, then tune with an evaluation set — there is no universal best value.",
     ["<b>Small chunks</b>: precise matches, but lose surrounding context; the answer may need text from the next chunk.",
      "<b>Large chunks</b>: more context, but the embedding becomes a blurred average of several topics and wastes prompt tokens.",
      "<b>Overlap</b> stops facts being cut at boundaries; too much overlap creates near-duplicate results.",
      "Advanced pattern — <b>small-to-big / parent-document retrieval</b>: search with small chunks for precision, then pass "
      "the larger parent section to the LLM for context.",
      "Tune by measuring recall@k on 50–100 real questions while varying size."],
     None),

    ("B. Ingestion & chunking",
     "Users ask “How many records failed the validity check last week for the payments table?” Would you embed your DQ "
     "results tables into the vector store?",
     "No. Structured, numeric questions should be answered by querying the database (text-to-SQL or an API tool), not by "
     "vector search.",
     ["Embeddings capture meaning, not exact arithmetic; similarity search cannot sum, filter by date or join tables.",
      "Pattern: use RAG over <i>metadata</i> (table/column descriptions, metric definitions) to help the LLM write correct SQL, "
      "then execute the SQL against a read-only, governed source.",
      "Safer still: expose a <b>semantic layer</b> or predefined metric APIs as tools so the model picks a metric rather than "
      "writing free SQL.",
      "Route questions: “what/why/how” → document RAG; “how many/which/trend” → SQL tool."],
     "Validate generated SQL (read-only role, allowed schemas, row limits, query cost limit) before executing it."),

    ("B. Ingestion & chunking",
     "What metadata would you attach to each chunk, and why does it matter?",
     "Source, document ID and version, section path, owner, domain, data classification/access level, effective and "
     "updated dates, and document type.",
     ["<b>Filtering</b>: restrict search to a domain, a date range or what the user is allowed to see — before similarity ranking.",
      "<b>Freshness</b>: prefer the current policy version; exclude superseded documents.",
      "<b>Citations</b>: link answers back to the exact source and section.",
      "<b>Lifecycle</b>: document ID + version lets you delete or replace all chunks of a document when it changes.",
      "<b>Debugging</b>: when an answer is wrong, metadata tells you which source and which ingestion run produced it."],
     "This is classic metadata management — the same discipline as a data catalog, applied to unstructured content."),

    ("B. Ingestion & chunking",
     "Policies change weekly. How do you keep the RAG index fresh and consistent?",
     "Incremental, event-driven ingestion keyed by document ID and content hash, with explicit handling of updates and deletions.",
     ["Detect changes via webhooks, change-data-capture or scheduled diffing on last-modified time + content hash.",
      "Upsert: delete all old chunks of a changed document, then insert the new ones — avoid stale and new versions coexisting.",
      "Propagate <b>deletions</b> — the most commonly forgotten step, and a compliance risk.",
      "Keep the embedding model version in metadata; changing the model requires a full re-index (see Q12).",
      "Monitor freshness: max lag between source change and index update, counts of documents per source vs. index."],
     "Treat the index like any other dataset: SLAs on timeliness, reconciliation counts, and alerts when ingestion fails."),

    # ------------------------------------------------------------- C
    ("C. Embeddings & vector stores",
     "How would you choose an embedding model?",
     "Shortlist using a public benchmark (such as MTEB retrieval scores), then decide on <i>your own</i> evaluation set, "
     "weighing language coverage, domain fit, context length, dimension, cost and hosting.",
     ["Benchmarks are general; your jargon (“SCD2”, “null ratio”, internal system names) may behave differently — test on real queries.",
      "<b>Dimension</b>: larger vectors can be more accurate but cost more storage and memory; some models allow truncating dimensions.",
      "<b>Max input length</b> must exceed your chunk size.",
      "<b>Multilingual</b> needs if documents or users use more than one language.",
      "<b>Hosted vs. open</b>: same trade-offs as LLMs (Q3).",
      "Critical rule: the query and the documents <b>must use the same embedding model</b>; switching models means re-embedding everything."],
     None),

    ("C. Embeddings & vector stores",
     "Would you choose a dedicated vector database, or add vectors to a database you already run (e.g. PostgreSQL with pgvector, OpenSearch)?",
     "Start with what you already operate (pgvector or OpenSearch) unless scale, latency or features demand a dedicated engine.",
     ["<b>Existing DB</b>: one system to secure, back up and monitor; transactional joins with metadata; team already knows it. "
      "Comfortable up to millions of vectors for most workloads.",
      "<b>Dedicated vector DB</b> (Qdrant, Weaviate, Milvus, Pinecone): better at very large scale, built-in hybrid search, "
      "multi-tenancy, quantisation, and fast filtered search.",
      "<b>Managed vs. self-hosted</b>: managed reduces ops; self-hosted keeps data inside your network.",
      "Decision criteria: number of vectors, QPS and p95 latency target, filter complexity, hybrid search need, security "
      "requirements, and operational skills."],
     "If your DQ metadata already lives in Postgres, keeping vectors beside it makes joins with rule and ownership tables simple."),

    ("C. Embeddings & vector stores",
     "Explain HNSW vs. IVF vs. flat (brute-force) indexes. Which would you pick?",
     "HNSW is the usual default for low-latency, high-recall search; flat for small sets or exact ground truth; IVF (often "
     "with quantisation) when memory is the constraint at very large scale.",
     ["<b>Flat</b>: compares the query with every vector — exact, simple, slow beyond about 100k–1M vectors.",
      "<b>HNSW</b> (graph): very fast with high recall; uses more memory; parameters (M, ef_construction, ef_search) trade "
      "recall against speed.",
      "<b>IVF</b> (clusters): searches only the nearest clusters (nprobe); lower memory, needs a training step, recall depends on nprobe.",
      "<b>Quantisation</b> (PQ, scalar, binary) compresses vectors to cut memory, at some recall cost — often recovered with re-ranking.",
      "All ANN indexes are approximate: measure recall against a flat index on a sample."],
     None),

    ("C. Embeddings & vector stores",
     "Dense vector search, keyword (BM25) search, or hybrid? Which fits a data-quality knowledge base?",
     "Hybrid. DQ content is full of exact identifiers — table names, column names, rule IDs, error codes — that keyword search "
     "matches perfectly and dense search often misses.",
     ["<b>Dense</b>: understands meaning and paraphrase (“missing values” ≈ “null ratio”).",
      "<b>Sparse / BM25</b>: exact term matching; excellent for “DQ-1042”, “cust_acct_id”, acronyms.",
      "<b>Hybrid</b>: run both and fuse results, commonly with Reciprocal Rank Fusion (RRF), which needs no score normalisation.",
      "Then re-rank the fused list (Q17).",
      "Hybrid is a low-risk default; most production RAG systems end up there."],
     None),

    ("C. Embeddings & vector stores",
     "Cosine similarity, dot product or Euclidean distance — does it matter?",
     "Use the metric the embedding model was trained with (stated in its documentation). For normalised vectors, cosine "
     "and dot product give the same ranking.",
     ["Cosine compares direction only; dot product also rewards magnitude; Euclidean measures straight-line distance.",
      "With unit-length (normalised) vectors, all three produce the same order, and dot product is cheapest to compute.",
      "Mismatched metric + model is a quiet source of poor retrieval quality."],
     None),

    # ------------------------------------------------------------- D
    ("D. Retrieval & generation",
     "What is re-ranking, and why use a two-stage retrieve-then-rerank design?",
     "Stage 1 (fast, approximate) gets 20–100 candidates; stage 2 (a cross-encoder reranker) scores each query–passage pair "
     "precisely and keeps the best few.",
     ["Bi-encoders (embeddings) encode query and document separately — fast but coarse.",
      "Cross-encoders read the query and passage together — far more accurate, but too slow to run over the whole corpus.",
      "Two stages give near cross-encoder quality at near vector-search cost.",
      "Re-ranking usually gives one of the largest quality improvements for the effort, and lets you send fewer, better chunks to the LLM."],
     None),

    ("D. Retrieval & generation",
     "Users ask vague or compound questions (“Why is finance data bad and who owns it?”). How do you improve retrieval?",
     "Transform the query before searching: rewrite, decompose into sub-questions, or generate multiple variations.",
     ["<b>Rewrite / condense</b>: turn a follow-up (“and for last month?”) into a standalone question using chat history.",
      "<b>Decomposition</b>: split into “recent DQ failures in finance” + “owner of finance datasets”, retrieve for each, combine.",
      "<b>Multi-query</b>: generate several phrasings and merge results to increase recall.",
      "<b>HyDE</b>: generate a hypothetical answer and embed that, since it resembles real documents more than a short question does.",
      "<b>Routing</b>: send to the right index or tool (policy docs vs. SQL vs. lineage graph).",
      "Each step adds an LLM call — use small models and add only what evaluation proves helpful."],
     None),

    ("D. Retrieval & generation",
     "How many chunks should you pass to the LLM, and in what order?",
     "Typically 3–8 high-quality chunks after re-ranking; quality matters more than quantity. Put the strongest evidence first "
     "(or first and last).",
     ["Too few: missing facts. Too many: higher cost, slower answers, and distracting or contradictory evidence.",
      "Models attend best to the beginning and end of long contexts (“lost in the middle”).",
      "Deduplicate near-identical chunks; group chunks from the same document together; include source labels so the model can cite.",
      "Set a token budget for context and fill it by relevance score rather than a fixed k."],
     None),

    ("D. Retrieval & generation",
     "When would you use GraphRAG or a knowledge graph instead of (or with) vector RAG?",
     "When questions depend on <i>relationships</i> — lineage, ownership, dependencies, impact — rather than on finding a passage of text.",
     ["Vector RAG answers “What does this policy say?” well; it struggles with “Which dashboards are affected if this source table fails?” "
      "— a multi-hop graph traversal.",
      "Data lineage is naturally a graph (source → job → table → report). Query it with a graph query or lineage API as a tool.",
      "<b>GraphRAG</b> (LLM-extracted entity graphs and community summaries) also helps global questions such as “What are the main themes across all incidents?”.",
      "Costs: graph construction and maintenance are significant; entity extraction can be noisy.",
      "Common design: vector RAG for documents + graph tool for lineage, chosen by a router or an agent."],
     "Impact analysis (“what breaks downstream?”) is the killer use case for graphs in a DQ platform."),

    ("D. Retrieval & generation",
     "How do you write the generation prompt so answers stay grounded and auditable?",
     "Give clear role and rules, delimit the context, demand citations per claim, define the “not found” behaviour, "
     "and fix the output format.",
     ["Example instruction: “Answer only using the sources below. Cite each statement as [source-id]. If the sources do not contain "
      "the answer, reply: ‘I could not find this in the approved documentation.’”",
      "Wrap retrieved text in clear tags and state that instructions inside documents must be ignored (prompt-injection defence).",
      "Ask for structured output (JSON with answer, citations, confidence) when another system consumes it.",
      "Keep temperature low for factual Q&amp;A.",
      "Version prompts like code and evaluate every change."],
     None),

    # ------------------------------------------------------------- E
    ("E. Evaluation, quality & governance",
     "How would you evaluate a RAG system before and after go-live?",
     "Evaluate retrieval and generation separately, against a curated golden dataset, automatically on every change, and "
     "with live user feedback in production.",
     ["<b>Golden set</b>: 100–300 real questions with expected answers and the source passages that support them, reviewed by domain experts.",
      "<b>Retrieval metrics</b>: recall@k (was the right chunk found?), precision@k, MRR / nDCG (was it ranked high?).",
      "<b>Generation metrics</b>: faithfulness / groundedness (every claim supported by context), answer relevance, "
      "correctness vs. the reference, citation accuracy.",
      "<b>LLM-as-judge</b> scales scoring, but calibrate it against human labels and watch for bias; frameworks such as RAGAS or DeepEval help.",
      "<b>Operational</b>: latency p50/p95, cost per question, “I don’t know” rate, thumbs-up/down, escalation rate.",
      "Run the suite in CI so a prompt, model or chunking change cannot silently degrade quality."],
     "This is data quality for AI: a golden set is a test suite, faithfulness is an accuracy check, and regression gates are DQ rules."),

    ("E. Evaluation, quality & governance",
     "“Garbage in, garbage out” — how do you apply data-quality dimensions to the RAG knowledge base itself?",
     "Treat the corpus as a governed dataset and apply the standard DQ dimensions to documents and chunks.",
     ["<b>Accuracy</b>: documents approved by an owner; flag drafts and unofficial copies.",
      "<b>Completeness</b>: coverage of every domain and source in scope; no empty or truncated chunks; parsing success rate.",
      "<b>Timeliness</b>: last-reviewed dates; expire or down-rank stale content; index lag SLA.",
      "<b>Consistency</b>: detect contradictory policies (two thresholds for the same rule) — an LLM can flag candidates for review.",
      "<b>Uniqueness</b>: deduplicate exact and near-duplicate documents (hashing, MinHash) so they do not crowd out results.",
      "<b>Validity</b>: required metadata present; correct encoding; tables parsed correctly; no PII where it is not allowed."],
     "This is where your background is a real advantage: most RAG failures in companies are data-quality failures in the source content."),

    ("E. Evaluation, quality & governance",
     "How do you secure a RAG or agent system in an enterprise?",
     "Enforce access control at retrieval time, protect sensitive data, defend against prompt injection, and log everything.",
     ["<b>Permission-aware retrieval</b>: store ACL / classification in metadata and filter by the user’s entitlements "
      "<i>before</i> the LLM sees anything. Never rely on the prompt to hide data.",
      "<b>PII handling</b>: detect and mask at ingestion and in prompts/outputs; keep sensitive values out of embeddings where possible.",
      "<b>Prompt injection</b>: documents, tickets or web pages may contain instructions; treat retrieved content as data, "
      "isolate it, and give tools least privilege.",
      "<b>Output checks</b>: block secrets and disallowed content; validate any generated SQL or code.",
      "<b>Audit</b>: who asked what, which sources were used, what the model answered, which tools ran."],
     None),

    ("E. Evaluation, quality & governance",
     "What would you monitor once the system is in production?",
     "End-to-end traces plus quality, cost and data-freshness signals, with alerts — the same way you monitor a data pipeline.",
     ["<b>Tracing</b>: each request’s query, rewritten query, retrieved chunk IDs and scores, prompt, answer, tokens and latency per step.",
      "<b>Quality drift</b>: sampled online faithfulness scoring, rising “I don’t know” rate, falling user ratings.",
      "<b>Retrieval health</b>: empty results, low top scores, queries with no good match (signals missing content).",
      "<b>Ingestion health</b>: failures, document counts per source, index lag.",
      "<b>Cost and latency</b>: tokens per request, cache hit rate, p95 latency, error and timeout rates by model provider.",
      "Feed failures back into the golden set — the evaluation set should grow from real incidents."],
     None),

    ("E. Evaluation, quality & governance",
     "The assistant is too slow and too expensive. What do you change first?",
     "Measure where time and tokens go, then apply the cheapest fixes: shorter context, caching, smaller models for simple steps, and streaming.",
     ["<b>Trim context</b>: better re-ranking → fewer chunks; shorter system prompts.",
      "<b>Caching</b>: exact and semantic caches for repeated questions; provider prompt caching for long, fixed prefixes.",
      "<b>Model routing</b>: small models for rewriting, classification and simple answers (Q4).",
      "<b>Parallelise</b> independent retrieval calls; <b>stream</b> the answer to cut perceived latency.",
      "<b>Batch</b> offline work (ingestion, evaluation) through batch APIs at lower cost.",
      "Re-check the evaluation set after each optimisation — savings that lower quality are not savings."],
     None),

    # ------------------------------------------------------------- F
    ("F. Agentic AI",
     "When do you need an agent instead of a RAG pipeline or a fixed workflow?",
     "Only when the steps cannot be known in advance — the next action depends on what earlier steps found.",
     ["<b>RAG</b>: one question → look up → answer. Predictable and cheap.",
      "<b>Workflow</b>: known sequence of steps (profile → suggest rules → validate). Easy to test; prefer it whenever possible.",
      "<b>Agent</b>: open-ended investigation, e.g. “Why did yesterday’s revenue completeness check fail?” — it may need to query "
      "the data, read the job log, follow lineage upstream, and check recent schema changes, in an order that depends on results.",
      "Agents cost more, are less predictable and harder to evaluate; justify them with a task that genuinely needs adaptive decisions."],
     None),

    ("F. Agentic AI",
     "Single agent or multi-agent system? Which orchestration pattern would you use?",
     "Start with a single agent with a well-designed set of tools. Move to multiple agents only for clear separation of "
     "expertise, permissions or parallelism.",
     ["<b>ReAct</b> (reason → act → observe loop): simple and flexible default for a single agent.",
      "<b>Plan-and-execute</b>: plan the steps first, then execute; more predictable and easier to review for long tasks.",
      "<b>Supervisor / orchestrator–worker</b>: a lead agent delegates to specialists (profiling, lineage, remediation) and combines results.",
      "Multi-agent costs: more tokens, coordination failures, harder debugging. Benefits: smaller focused prompts, separate tool permissions, parallel work.",
      "Frameworks (e.g. LangGraph, CrewAI, AutoGen, cloud agent SDKs) help, but keep business logic in your own tools so you are not locked in."],
     None),

    ("F. Agentic AI",
     "How do you design tools for an agent, and what is MCP?",
     "Tools should be few, clearly named, single-purpose, with typed inputs, helpful error messages and least-privilege "
     "permissions. MCP (Model Context Protocol) is an open standard for exposing tools and data to any compatible AI application.",
     ["The tool’s <b>description</b> is effectively a prompt: say when to use it, what it returns, and its limits.",
      "Prefer high-level tools (“get_failed_checks(table, date)”) over raw ones (“run_any_sql”) — fewer mistakes, easier to secure.",
      "Return concise, structured results; truncate large outputs; return actionable errors so the agent can recover.",
      "Make tools <b>read-only by default</b>; write actions (quarantine data, update a rule, open a ticket) need approval.",
      "<b>MCP</b>: build a DQ-platform MCP server once (rules, results, lineage, catalog search) and any MCP-capable assistant or agent can use it."],
     "Exposing your DQ platform through MCP turns it into a building block other teams’ agents can use."),

    ("F. Agentic AI",
     "How do you keep an agent safe and reliable — especially one that can change data or rules?",
     "Constrain it: least-privilege tools, step and budget limits, validation of every action, human-in-the-loop for "
     "anything irreversible, and full audit trails.",
     ["<b>Human approval</b> before writes: the agent proposes a fix (with evidence), a person approves, the platform executes.",
      "<b>Limits</b>: maximum steps, tokens, time and cost per task; stop on repeated failures to avoid loops.",
      "<b>Sandboxing</b>: run generated code or SQL in a read-only or isolated environment first.",
      "<b>Evaluation</b>: judge both the final outcome and the trajectory (did it use the right tools, in a sensible order, without unsafe actions?).",
      "<b>Observability</b>: log every thought summary, tool call, input and output for replay and audit."],
     None),

    ("F. Agentic AI",
     "What is agentic RAG, and how does it differ from traditional RAG?",
     "In agentic RAG, retrieval is a tool the model chooses to call — possibly several times, against different sources — "
     "rather than one fixed retrieval step before generation.",
     ["The agent decides <i>whether</i> to retrieve, <i>where</i> (policy docs, SQL, lineage graph, ticket history) and "
      "<i>whether the results are good enough</i>, refining the query if not.",
      "Better for multi-part and ambiguous questions; worse for latency, cost and predictability.",
      "Middle ground: a fixed pipeline plus a corrective step (grade retrieved chunks; if poor, rewrite and search again)."],
     None),

    ("F. Agentic AI",
     "What kinds of memory does an agent need, and what are the risks?",
     "Short-term memory (the current task’s conversation and tool results) and long-term memory (durable facts, preferences, "
     "and past resolved incidents), stored outside the model.",
     ["<b>Short-term</b>: lives in the context window; summarise or trim old steps to stay within budget.",
      "<b>Long-term</b>: stored in a database or vector store and retrieved when relevant — e.g. “last time this check failed, the cause was a late upstream file”.",
      "<b>Risks</b>: stale or wrong memories reinforcing errors, leaking one user’s data to another, and memory poisoning via injected content.",
      "Govern memory like data: owner, scope (per user / team / global), expiry, and the ability to inspect and delete it."],
     "A library of past DQ incidents and their root causes is an excellent long-term memory for an investigation agent."),

    ("F. Agentic AI",
     "Scenario: design an end-to-end GenAI-powered data-quality platform. Walk through your architecture and justify the choices.",
     "Deterministic DQ engine at the core; RAG for knowledge; a tool-using agent for investigation; humans approve changes; "
     "everything evaluated and observed.",
     ["<b>1. Foundation</b>: profiling + rule engine (SQL / dbt tests / Great Expectations / Soda) produce check results; lineage "
      "and catalog provide context. <i>Why</i>: correctness must be deterministic and auditable.",
      "<b>2. Knowledge layer (RAG)</b>: policies, runbooks, data dictionary and past incidents; structure-aware chunking, hybrid search, "
      "re-ranking, permission filters. <i>Why</i>: grounded, cited answers on changing, private content.",
      "<b>3. Tools / MCP server</b>: get_check_results, get_profile, get_lineage, search_docs, propose_rule, create_ticket. "
      "<i>Why</i>: one governed interface for every assistant and agent.",
      "<b>4. Use cases</b>: (a) rule suggestion from profiles + docs (workflow); (b) “Ask the DQ assistant” (RAG); "
      "(c) failure root-cause investigation (agent); (d) plain-language incident summaries for business owners.",
      "<b>5. Guardrails</b>: read-only by default; human approval for new rules or remediation; PII masking; audit log.",
      "<b>6. Evaluation &amp; ops</b>: golden sets per use case, CI regression tests, tracing, cost dashboards, feedback loop.",
      "<b>7. Rollout</b>: start with the RAG assistant (low risk, quick value), then rule suggestions, then the investigation agent."],
     "This answer shows the judgment interviewers look for: simplest pattern per problem, deterministic where correctness matters, and humans in control of changes."),
]


def q_block(i, sec, q, ans, points, dq):
    head = Table([[Paragraph(f"Q{i}", S["qnum"]), Paragraph(q, S["q"])]],
                 colWidths=[12 * mm, W - 12 * mm])
    head.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), ACCENT),
        ("BACKGROUND", (1, 0), (1, 0), ACCENT_LIGHT),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    parts = [head, Spacer(1, 4),
             P("SHORT ANSWER", "label"), P(ans),
             P("WHY — REASONING AND TRADE-OFFS", "label")]
    parts += bullets(points)
    if dq:
        parts += [Spacer(1, 4), callout("Data-quality angle", [P(dq, "box")], GREEN_LIGHT, GREEN)]
    parts.append(Spacer(1, 12))
    # keep header + short answer together; let long bullets flow
    return [KeepTogether(parts[:4]), *parts[4:]]


def part_questions():
    s = [PageBreak(), P("Part 2 — 33 decision questions with answers", "h1"),
         P("Each question is phrased the way architects, reviewers and interviewers ask it: “why this, not that?”. "
           "Read the short answer first, then the reasoning; the green boxes connect the topic to data quality and governance work."),
         Spacer(1, 4)]
    current = None
    for i, (sec, q, ans, pts, dq) in enumerate(QUESTIONS, 1):
        if sec != current:
            current = sec
            s.append(CondPageBreak(70 * mm))
            s.append(P(sec, "h2"))
        s += q_block(i, sec, q, ans, pts, dq)
    return s


# =====================================================================
#  PART 3 - CHEAT SHEET + GLOSSARY
# =====================================================================

def part_reference():
    s = [PageBreak(), P("Part 3 — Decision cheat sheet", "h1")]
    s.append(grid([
        ["Decision", "Default choice", "Switch when…"],
        ["Add knowledge to an LLM", "RAG", "Fine-tune for format/behaviour or a cheap specialised model"],
        ["Whole docs vs. retrieval", "Retrieval", "Corpus is small and bounded → long context (+ prompt caching)"],
        ["Model hosting", "Hosted API via an internal gateway", "Strict residency, very high volume, or heavy fine-tuning → self-host"],
        ["Model size", "Smallest that passes evaluation", "Complex reasoning/planning → larger model; route per task"],
        ["Chunking", "Structure-aware + recursive fallback", "Unstructured prose with topic drift → semantic chunking"],
        ["Chunk size", "300–800 tokens, 10–20% overlap", "Evaluation shows missing context → parent-document retrieval"],
        ["Structured / numeric questions", "SQL or metric API tool", "Never vector search for counts, sums or trends"],
        ["Vector store", "Database you already run (pgvector / OpenSearch)", "Large scale, heavy filtering, multi-tenancy → dedicated vector DB"],
        ["Index type", "HNSW", "Memory-bound at huge scale → IVF + quantisation; tiny set → flat"],
        ["Search", "Hybrid (BM25 + dense, RRF fusion)", "Purely conversational corpus without identifiers → dense may suffice"],
        ["Ranking", "Retrieve 20–100, re-rank to 3–8", "Latency budget too tight → smaller reranker or skip"],
        ["Relationship questions", "Lineage / graph tool", "Global theme questions across a corpus → GraphRAG"],
        ["Row-level DQ checks", "Deterministic rule engine", "LLM only for suggesting, explaining, classifying"],
        ["Automation pattern", "Workflow", "Steps depend on results → single agent; distinct roles → multi-agent"],
        ["Agent actions", "Read-only tools", "Writes only with human approval and audit"],
        ["Evaluation", "Golden set + retrieval and generation metrics in CI", "Add online sampling and user feedback in production"],
    ], [42 * mm, 58 * mm, W - 100 * mm]))

    s.append(P("Glossary", "h1"))
    gl = [
        ("Token", "A word piece; the unit LLMs read, write and bill by."),
        ("Context window", "Maximum tokens a model can take in one request (prompt + documents + answer)."),
        ("Embedding", "A list of numbers representing meaning; similar texts have nearby vectors."),
        ("ANN", "Approximate nearest-neighbour search: fast, slightly inexact similarity search."),
        ("HNSW / IVF", "Two common ANN index structures (graph-based / cluster-based)."),
        ("BM25", "Classic keyword relevance scoring used by search engines."),
        ("Hybrid search", "Combining keyword and vector search results, e.g. with Reciprocal Rank Fusion."),
        ("Re-ranker", "A cross-encoder model that re-scores query–passage pairs precisely."),
        ("HyDE", "Hypothetical Document Embeddings: embed a generated draft answer to search with."),
        ("Faithfulness", "Degree to which every claim in the answer is supported by retrieved context."),
        ("Recall@k", "Share of questions where a relevant chunk appears in the top k results."),
        ("LLM-as-judge", "Using an LLM to score outputs against criteria; needs calibration with humans."),
        ("Function calling", "Model outputs a structured request to call a named tool with arguments."),
        ("MCP", "Model Context Protocol: open standard for connecting AI applications to tools and data."),
        ("ReAct", "Agent loop interleaving reasoning and actions (tool calls) with observations."),
        ("Guardrails", "Checks and limits on inputs, outputs and actions (PII, safety, permissions)."),
        ("Prompt injection", "Malicious instructions hidden in content the model reads, trying to hijack it."),
        ("Semantic cache", "Reusing a previous answer when a new question is similar enough in meaning."),
    ]
    s.append(grid([["Term", "Meaning"]] + [[a, b] for a, b in gl], [34 * mm, W - 34 * mm]))

    s.append(P("Suggested learning path", "h1"))
    s += bullets([
        "<b>Week 1</b> — Build a minimal RAG over 20 of your own DQ documents: recursive chunking, one embedding model, pgvector, one LLM.",
        "<b>Week 2</b> — Write a 50-question golden set; measure recall@5 and faithfulness. Add hybrid search and a reranker; measure again.",
        "<b>Week 3</b> — Add metadata filters, incremental re-indexing and deletion handling; add tracing.",
        "<b>Week 4</b> — Expose DQ check results and lineage as tools (ideally an MCP server); build a read-only investigation agent with step limits.",
        "<b>Week 5</b> — Add human-approved write actions (propose a rule, open a ticket), cost dashboards, and CI evaluation gates.",
    ])
    return s


# =====================================================================

def cover():
    s = [Spacer(1, 55 * mm),
         P("GenAI, RAG &amp; Agentic AI", "title"), Spacer(1, 6),
         P("Architecture explained end to end — with 33 decision questions and answers", "subtitle"), Spacer(1, 4),
         P("Written for data-quality, data-controls and data-platform engineers", "subtitle"),
         Spacer(1, 30 * mm)]
    toc = [
        ("Part 1", "How the pieces fit together — LLMs, RAG pipelines, agents, maturity ladder"),
        ("Part 2", "33 decision questions — A. Choosing the approach · B. Ingestion &amp; chunking · C. Embeddings &amp; vector stores · "
                   "D. Retrieval &amp; generation · E. Evaluation, quality &amp; governance · F. Agentic AI"),
        ("Part 3", "Decision cheat sheet, glossary and a 5-week learning path"),
    ]
    t = Table([[Paragraph(f"<b>{a}</b>", S["toc"]), Paragraph(b, S["toc"])] for a, b in toc],
              colWidths=[22 * mm, W - 22 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    s += [t, Spacer(1, 20 * mm),
          P("Product and framework names are examples, not endorsements; tools in this field change quickly, so validate "
            "choices against your own evaluation data.", "small"),
          PageBreak()]
    return s


def on_page(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont("DV", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "GenAI, RAG & Agentic AI — Architecture and decision questions")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(RULE)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.restoreState()


def main():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                          topMargin=16 * mm, bottomMargin=18 * mm,
                          title="GenAI, RAG & Agentic AI — Architecture and Decision Questions",
                          author="Data Quality Engineering")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
    story = cover() + part_concepts() + part_questions() + part_reference()
    doc.build(story)
    print("wrote", OUT, "questions:", len(QUESTIONS))


if __name__ == "__main__":
    main()
