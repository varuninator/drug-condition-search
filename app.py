"""Streamlit interface for the CS410 Drug-Condition Search project."""
import json
from pathlib import Path

import streamlit as st

from keyword_search import DEFAULT_DATA, load_documents, search as keyword_search, supporting_passages, tokenize
from tfidf_search import TfidfSearch
from bm25_search import BM25Search
from expanded_search import ExpandedBM25Search
from query_expansion import load_synonyms
from drug_lookup import lookup

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Drug-Condition Search", page_icon="🔎", layout="wide")


@st.cache_resource
def resources(csv_stamp, synonym_stamp, manifest_stamp):
    documents = load_documents(DEFAULT_DATA)
    manifest_path = ROOT / "data/collection_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"records": []}
    aliases = {row["setid"]: row["query"] for row in manifest["records"]}
    methods = {"TF-IDF": TfidfSearch(documents), "BM25": BM25Search(documents),
               "BM25 + Synonyms": ExpandedBM25Search(documents, load_synonyms(ROOT / "data/synonyms.json"))}
    return documents, aliases, methods


def stamp(name):
    path = ROOT / "data" / name
    return path.stat().st_mtime_ns if path.exists() else None


try:
    documents, aliases, methods = resources(
        stamp(DEFAULT_DATA.name), stamp("synonyms.json"), stamp("collection_manifest.json")
    )
except (OSError, ValueError, KeyError) as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()

st.caption("CS410 · INFORMATION RETRIEVAL")
st.title("Drug-Condition Search")
st.write("Explore drug indications with ranked search and evidence from DailyMed labels.")
st.caption(f"{len(documents)} drug labels · 4 search methods · Original source passages")

with st.sidebar:
    st.header("Search settings")
    mode = st.radio("Search direction", ["Condition → Drugs", "Drug → Conditions"])
    algorithm = st.selectbox("Search method", ["Keyword", "TF-IDF", "BM25", "BM25 + Synonyms"],
                             index=3, disabled=mode == "Drug → Conditions")
    limit = st.selectbox("Maximum results", [5, 10, 20, 50, 100], index=1)
    st.divider()
    st.caption("Educational text-search tool. Results are not personalized treatment recommendations.")
    with st.expander("How the methods work"):
        st.write("Keyword requires every query word and sorts alphabetically. TF-IDF and BM25 rank word matches. BM25 + Synonyms adds curated terminology and requires a complete recognized condition phrase.")
        st.write("Drug lookup uses condition vocabulary and indication rules; its list can be incomplete. Scores are text relevance, not treatment quality, and differ between methods.")

is_drug = mode == "Drug → Conditions"
with st.form("search_form"):
    query = st.text_input("Drug name" if is_drug else "Condition", placeholder="e.g. fluoxetine" if is_drug else "e.g. migraine, depression, high blood pressure")
    submitted = st.form_submit_button("Search", type="primary")

# Remember the submitted query, but never relabel stale results when settings change.
settings = (mode, algorithm, limit)
if st.session_state.get("settings") != settings:
    st.session_state.pop("submitted_query", None)
    st.session_state.settings = settings
if submitted:
    st.session_state.submitted_query = query.strip()

if "submitted_query" not in st.session_state:
    st.info("Enter a drug name to explore its indication text." if is_drug else "Enter a condition to compare matching drug labels.")
    st.stop()

active_query = st.session_state.submitted_query
if not tokenize(active_query):
    st.warning("Enter a drug name or condition before searching.")
    st.stop()

evidence_query = active_query
if is_drug:
    results = lookup(documents, active_query, aliases)
elif algorithm == "Keyword":
    results = keyword_search(documents, active_query)
else:
    engine = methods[algorithm]
    results = engine.search(active_query)
    if algorithm == "BM25 + Synonyms":
        expansion = engine.expand(active_query)
        evidence_query = expansion["expanded_query"]
        st.caption("Added phrases: " + (", ".join(expansion["added_phrases"]) or "none"))
        with st.expander("View expanded search terms"):
            st.write(evidence_query)

st.subheader(f"Results for “{active_query}”")
st.caption(f"{len(results)} matching labels · Showing {min(limit, len(results))} · " + ("Drug lookup" if is_drug else algorithm))
if not results:
    st.info("No matches. Check spelling or try another term. Spelling correction is not enabled.")
    st.stop()

for position, row in enumerate(results[:limit], 1):
    with st.container(border=True):
        title = row["drug_name"].split(" [")[0]
        st.subheader(f"{position}. {title}")
        st.caption(row["drug_name"])
        if "score" in row:
            st.caption(f"Text relevance score: {row['score']:.4f}")
        if is_drug:
            conditions = row["conditions"]
            if not conditions:
                st.info("No conditions detected by the current rules. Read the full indication text below.")
            for condition in conditions:
                with st.expander(condition["condition"], expanded=len(conditions) <= 2):
                    st.write(condition["evidence"][0])
            st.caption("Detected conditions may be incomplete. Read evidence for treatment vs prevention, age, formulation and restrictions.")
        else:
            passages = supporting_passages(row["indications"], evidence_query)
            st.markdown("**Supporting indication text**")
            if passages:
                st.write(passages[0])
                if len(passages) > 1:
                    with st.expander("More matching passages"):
                        for passage in passages[1:]: st.write(passage)
        with st.expander("Full indications and usage", expanded=is_drug and not row["conditions"]):
            st.write(row["indications"])
        st.link_button("Read DailyMed label", row["source_url"])
