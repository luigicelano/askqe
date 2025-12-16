#!/usr/bin/env python3
"""
Consolidate existing AskQE results into a baseline report
This captures the pre-RAG performance for later comparison
"""
import json
import argparse
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau
from datetime import datetime


def load_jsonl(filepath):
    """Load JSONL file"""
    data = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
    except FileNotFoundError:
        print(f"Warning: {filepath} not found")
        return []
    return data


def compute_decision_accuracy(decisions, human_ratings):
    """Compute decision accuracy against human ratings"""
    if not decisions or not human_ratings:
        return {}

    # Map human ratings to accept/reject
    # Assuming human ratings have a 'rating' or 'score' field
    # You may need to adjust this based on actual format
    threshold = 3.0  # Adjust based on rating scale

    correct = 0
    total = 0
    for dec, human in zip(decisions, human_ratings):
        pred_decision = dec.get('decision', 'unknown')
        human_score = human.get('rating', human.get('score', 0))

        # Map human score to decision
        human_decision = 'accept' if human_score >= threshold else 'reject'

        if pred_decision == human_decision:
            correct += 1
        total += 1

    return {
        'accuracy': correct / total if total > 0 else 0,
        'total': total,
        'correct': correct
    }


def compute_kendall_tau(predictions, ground_truth, pred_key='num_mismatches', gt_key='rating'):
    """Compute Kendall's Tau correlation"""
    if not predictions or not ground_truth:
        return 0.0

    pred_scores = [p.get(pred_key, 0) for p in predictions]
    gt_scores = [g.get(gt_key, 0) for g in ground_truth]

    if len(pred_scores) != len(gt_scores):
        print(f"Warning: Length mismatch {len(pred_scores)} vs {len(gt_scores)}")
        return 0.0

    try:
        tau, p_value = kendalltau(pred_scores, gt_scores)
        return tau
    except:
        return 0.0


def compute_f1_stats(f1_data):
    """Compute F1 statistics"""
    if not f1_data:
        return {}

    f1_scores = []
    em_scores = []
    for entry in f1_data:
        if 'f1' in entry:
            f1_scores.append(entry['f1'])
        if 'exact_match' in entry:
            em_scores.append(entry['exact_match'])

    return {
        'f1_mean': np.mean(f1_scores) if f1_scores else 0,
        'f1_std': np.std(f1_scores) if f1_scores else 0,
        'em_mean': np.mean(em_scores) if em_scores else 0,
        'em_std': np.std(em_scores) if em_scores else 0,
        'count': len(f1_scores)
    }


def compute_sbert_stats(sbert_data):
    """Compute SBERT similarity statistics"""
    if not sbert_data:
        return {}

    similarities = [entry.get('cosine_similarity', 0) for entry in sbert_data]

    return {
        'mean': np.mean(similarities) if similarities else 0,
        'std': np.std(similarities) if similarities else 0,
        'median': np.median(similarities) if similarities else 0,
        'count': len(similarities)
    }


def analyze_baseline(biomqm_dir):
    """Analyze baseline AskQE performance"""
    biomqm_path = Path(biomqm_dir)

    print("Loading baseline data...")

    # Load all data
    decisions_n5 = load_jsonl(biomqm_path / 'human_simulation/num_mismatch/askqe_intuitive_n5.jsonl')
    decisions_n3 = load_jsonl(biomqm_path / 'human_simulation/num_mismatch/askqe_intuitive_n3.jsonl')

    f1_data = load_jsonl(biomqm_path / 'human_simulation/raw/askqe_f1.jsonl')
    sbert_data = load_jsonl(biomqm_path / 'human_simulation/raw/askqe_sbert.jsonl')
    human_ratings = load_jsonl(biomqm_path / 'human_simulation/raw/human_ratings.jsonl')

    xcomet_data = load_jsonl(biomqm_path / 'baselines/xcomet-qe/dev_xcomet.jsonl')
    btscore_data = load_jsonl(biomqm_path / 'baselines/bt-score/dev_btscore.jsonl')
    metricx_data = load_jsonl(biomqm_path / 'baselines/metricx/dev_metricx.jsonl')

    print(f"Loaded {len(decisions_n5)} examples")

    # Compute statistics
    results = {
        'timestamp': datetime.now().isoformat(),
        'dataset_size': len(decisions_n5),
    }

    # Decision statistics
    if decisions_n5:
        accept_count = sum(1 for d in decisions_n5 if d.get('decision') == 'accept')
        results['decision_stats'] = {
            'threshold': 5,
            'accept_count': accept_count,
            'reject_count': len(decisions_n5) - accept_count,
            'accept_rate': accept_count / len(decisions_n5)
        }

        # Average mismatches
        mismatches = [d.get('num_mismatches', 0) for d in decisions_n5]
        results['mismatch_stats'] = {
            'mean': np.mean(mismatches),
            'std': np.std(mismatches),
            'median': np.median(mismatches),
            'max': np.max(mismatches)
        }

    # F1 and EM statistics
    results['f1_stats'] = compute_f1_stats(f1_data)

    # SBERT statistics
    results['sbert_stats'] = compute_sbert_stats(sbert_data)

    # Correlation with human ratings
    if human_ratings:
        results['kendall_tau_n5'] = compute_kendall_tau(decisions_n5, human_ratings)
        results['kendall_tau_n3'] = compute_kendall_tau(decisions_n3, human_ratings)

        # Decision accuracy
        results['decision_accuracy'] = compute_decision_accuracy(decisions_n5, human_ratings)

    # Baseline comparisons
    if xcomet_data and human_ratings:
        results['xcomet_kendall'] = compute_kendall_tau(
            xcomet_data, human_ratings,
            pred_key='xcomet_score', gt_key='rating'
        )

    if btscore_data and human_ratings:
        results['btscore_kendall'] = compute_kendall_tau(
            btscore_data, human_ratings,
            pred_key='bertscore', gt_key='rating'
        )

    return results


def generate_markdown_report(results, output_path):
    """Generate markdown baseline report"""

    report = f"""# AskQE Baseline Report (Pre-RAG Enhancement)

**Generated:** {results['timestamp']}
**Dataset:** BioMQM dev set
**Examples:** {results['dataset_size']}
**System:** Current AskQE (no RAG)

---

## Executive Summary

This baseline captures the current AskQE performance before RAG enhancement.
Use these metrics to measure improvement after adding factual verification.

---

## Decision Performance

| Metric | Value | Notes |
|--------|-------|-------|
| Decision Threshold | {results.get('decision_stats', {}).get('threshold', 'N/A')} | Max allowed mismatches |
| Accept Rate | {results.get('decision_stats', {}).get('accept_rate', 0)*100:.1f}% | Translations accepted |
| Reject Rate | {100 - results.get('decision_stats', {}).get('accept_rate', 0)*100:.1f}% | Translations rejected |
| Avg Mismatches | {results.get('mismatch_stats', {}).get('mean', 0):.2f} ± {results.get('mismatch_stats', {}).get('std', 0):.2f} | Source vs MT answer differences |
| Max Mismatches | {results.get('mismatch_stats', {}).get('max', 0):.0f} | Worst case |

---

## Correlation with Human Judgments

| System | Kendall's Tau | Notes |
|--------|---------------|-------|
| **AskQE (threshold=5)** | **{results.get('kendall_tau_n5', 0):.3f}** | Our baseline |
| AskQE (threshold=3) | {results.get('kendall_tau_n3', 0):.3f} | Stricter threshold |
| xCOMET-QE | {results.get('xcomet_kendall', 0):.3f} | Learned QE metric |
| BT-score | {results.get('btscore_kendall', 0):.3f} | Backtranslation-based |

**Target for RAG:** Improve Kendall's Tau by detecting factual errors that current AskQE misses.

---

## Answer Comparison Metrics

### String-based Metrics (F1, Exact Match)

| Metric | Mean | StdDev | Count |
|--------|------|--------|-------|
| F1 Score | {results.get('f1_stats', {}).get('f1_mean', 0):.3f} | {results.get('f1_stats', {}).get('f1_std', 0):.3f} | {results.get('f1_stats', {}).get('count', 0)} |
| Exact Match | {results.get('f1_stats', {}).get('em_mean', 0):.3f} | {results.get('f1_stats', {}).get('em_std', 0):.3f} | {results.get('f1_stats', {}).get('count', 0)} |

### Semantic Similarity (SBERT)

| Metric | Value | Notes |
|--------|-------|-------|
| Mean Cosine Similarity | {results.get('sbert_stats', {}).get('mean', 0):.4f} | Src vs MT answers |
| StdDev | {results.get('sbert_stats', {}).get('std', 0):.4f} | Variation |
| Median | {results.get('sbert_stats', {}).get('median', 0):.4f} | Central tendency |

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

✅ **Kendall's Tau:** {results.get('kendall_tau_n5', 0):.3f}
✅ **Accept Rate:** {results.get('decision_stats', {}).get('accept_rate', 0)*100:.1f}%
✅ **Avg Mismatches:** {results.get('mismatch_stats', {}).get('mean', 0):.2f}
✅ **F1 Score:** {results.get('f1_stats', {}).get('f1_mean', 0):.3f}
✅ **SBERT Similarity:** {results.get('sbert_stats', {}).get('mean', 0):.4f}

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
"""

    with open(output_path, 'w') as f:
        f.write(report)

    print(f"\n✅ Baseline report generated: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Consolidate AskQE baseline results')
    parser.add_argument('--biomqm_dir', default='biomqm',
                        help='Path to biomqm directory')
    parser.add_argument('--output_dir', default='baseline_results',
                        help='Output directory for baseline report')
    args = parser.parse_args()

    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)

    # Analyze baseline
    results = analyze_baseline(args.biomqm_dir)

    # Convert numpy types to Python types for JSON serialization
    def convert_numpy(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, dict):
            return {k: convert_numpy(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_numpy(i) for i in obj]
        return obj

    results = convert_numpy(results)

    # Save raw results as JSON
    json_output = output_dir / 'baseline_metrics.json'
    with open(json_output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✅ Raw metrics saved: {json_output}")

    # Generate markdown report
    report_output = output_dir / 'BASELINE_REPORT.md'
    generate_markdown_report(results, report_output)

    # Print summary
    print("\n" + "="*60)
    print("BASELINE SUMMARY")
    print("="*60)
    print(f"Dataset size: {results['dataset_size']}")
    print(f"Kendall's Tau: {results.get('kendall_tau_n5', 0):.3f}")
    print(f"Accept rate: {results.get('decision_stats', {}).get('accept_rate', 0)*100:.1f}%")
    print(f"F1 Score: {results.get('f1_stats', {}).get('f1_mean', 0):.3f}")
    print(f"SBERT similarity: {results.get('sbert_stats', {}).get('mean', 0):.4f}")
    print("="*60)
    print("\n✅ Baseline established! You're ready to implement RAG.")


if __name__ == '__main__':
    main()
