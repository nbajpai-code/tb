"""Benchmark prompt n-gram contamination and training-corpus leakage detector."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Dict, List, Mapping, Sequence, Set

_TOK_RE = re.compile(r"[a-z0-9_]+")


@dataclass(frozen=True)
class TaskContamination:
    """Contamination score for a single benchmark task against reference corpora."""

    task_id: str
    max_containment: float
    matched_source: str
    risk_level: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ContaminationReport:
    """Aggregate benchmark contamination audit report with SHA-256 digest."""

    ngram_size: int
    total_tasks: int
    high_risk_count: int
    medium_risk_count: int
    clean_count: int
    tasks: List[TaskContamination]
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["tasks"] = [t.to_dict() for t in self.tasks]
        return data


def _ngrams(text: str, n: int) -> Set[tuple[str, ...]]:
    toks = _TOK_RE.findall(text.lower())
    if len(toks) < n:
        return {tuple(toks)} if toks else set()
    return {tuple(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def detect_contamination(
    benchmark_tasks: Mapping[str, str],
    reference_corpus: Mapping[str, str],
    ngram_size: int = 5,
    high_threshold: float = 0.50,
    medium_threshold: float = 0.25,
) -> ContaminationReport:
    """Measure n-gram containment overlap between benchmark prompts and reference documents."""
    if ngram_size < 2:
        raise ValueError("ngram_size must be >= 2.")
    if not (0.0 < medium_threshold <= high_threshold <= 1.0):
        raise ValueError("Require 0 < medium_threshold <= high_threshold <= 1.")

    ref_grams = {src: _ngrams(txt, ngram_size) for src, txt in reference_corpus.items()}
    results: List[TaskContamination] = []
    high_n = med_n = clean_n = 0

    for task_id, prompt in sorted(benchmark_tasks.items()):
        t_grams = _ngrams(prompt, ngram_size)
        best_score = 0.0
        best_src = ""
        if t_grams:
            for src, r_grams in ref_grams.items():
                overlap = len(t_grams & r_grams) / len(t_grams)
                if overlap > best_score:
                    best_score = overlap
                    best_src = src

        if best_score >= high_threshold:
            risk = "HIGH"
            high_n += 1
        elif best_score >= medium_threshold:
            risk = "MEDIUM"
            med_n += 1
        else:
            risk = "CLEAN"
            clean_n += 1

        results.append(
            TaskContamination(
                task_id=task_id,
                max_containment=round(best_score, 4),
                matched_source=best_src if best_score > 0 else "",
                risk_level=risk,
            )
        )

    sig = json.dumps(
        {"n": ngram_size, "high": high_n, "med": med_n, "clean": clean_n},
        sort_keys=True,
    )
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return ContaminationReport(
        ngram_size=ngram_size,
        total_tasks=len(results),
        high_risk_count=high_n,
        medium_risk_count=med_n,
        clean_count=clean_n,
        tasks=results,
        digest_sha256=digest,
    )
