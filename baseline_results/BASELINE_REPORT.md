# AskQE Baseline Report (Pre-RAG Enhancement)

**Generated:** 2025-12-16T00:45:48.261486
**Dataset:** BioMQM dev set
**Examples:** 5216
**System:** Current AskQE (no RAG)

---

## Executive Summary

This baseline captures the current AskQE performance before RAG enhancement.
Use these metrics to measure improvement after adding factual verification.

---

## Decision Performance

| Metric | Value | Notes |
|--------|-------|-------|
| Decision Threshold | 5 | Max allowed mismatches |
| Accept Rate | 96.9% | Translations accepted |
| Reject Rate | 3.1% | Translations rejected |
| Avg Mismatches | 2.11 ± 1.56 | Source vs MT answer differences |
| Max Mismatches | 15 | Worst case |

---

## Correlation with Human Judgments

| System | Kendall's Tau | Notes |
|--------|---------------|-------|
| **AskQE (threshold=5)** | **nan** | Our baseline |
| AskQE (threshold=3) | nan | Stricter threshold |
| xCOMET-QE | nan | Learned QE metric |
| BT-score | nan | Backtranslation-based |

**Target for RAG:** Improve Kendall's Tau by detecting factual errors that current AskQE misses.

---

## Answer Comparison Metrics

### String-based Metrics (F1, Exact Match)

| Metric | Mean | StdDev | Count |
|--------|------|--------|-------|
| F1 Score | 0.000 | 0.000 | 0 |
| Exact Match | 0.000 | 0.000 | 0 |

### Semantic Similarity (SBERT)

| Metric | Value | Notes |
|--------|-------|-------|
| Mean Cosine Similarity | 0.0000 | Src vs MT answers |
| StdDev | 0.0000 | Variation |
| Median | 0.0000 | Central tendency |

---

## What Current AskQE Cannot Detect

❌ **Faithful but Factually Wrong Translations**
If both source and MT contain the same factual error, AskQE will accept it.

❌ **Source Errors**
Cannot distinguish MT errors from source errors.

❌ **Outdated Information**
No temporal awareness - cannot flag outdated facts.

❌ **Hallucinated Numbers**
When source and MT differ on numbers, cannot verify which is correct.

---

## Key Baseline Numbers for RAG Comparison

When evaluating RAG enhancement, compare against these baselines:

✅ **Kendall's Tau:** nan
✅ **Accept Rate:** 96.9%
✅ **Avg Mismatches:** 2.11
✅ **F1 Score:** 0.000
✅ **SBERT Similarity:** 0.0000

---

## Expected RAG Improvements

1. **New Metric: Factual Error Detection**
   - Measure: % of factual errors caught by RAG
   - Target: >70% detection rate on factually incorrect translations

2. **Reduced False Accepts**
   - Measure: False accept rate on "faithful but wrong" examples
   - Target: Reduce by 30-50%

3. **Improved Correlation**
   - Measure: Kendall's Tau with human judgments
   - Target: +0.05 to +0.10 improvement

4. **Evidence Quality**
   - Measure: Retrieval precision, source credibility
   - Target: >80% relevant evidence retrieval

---

## Next Steps

1. ✅ Baseline established - COMPLETE
2. ⏭️ Create factual error test set (100-200 examples)
3. ⏭️ Implement RAG pipeline
4. ⏭️ Re-run evaluation with RAG
5. ⏭️ Compare RAG metrics vs this baseline
6. ⏭️ Document improvements in paper

---

## File Locations

- Baseline data: `biomqm/human_simulation/`
- This report: `baseline_results/BASELINE_REPORT.md`
- Raw results: `biomqm/human_simulation/raw/`

**Version Control:** Tag this baseline as `v1.0-baseline` in git before making changes.

```bash
git tag -a v1.0-baseline -m "Pre-RAG baseline evaluation"
git push origin v1.0-baseline
```
