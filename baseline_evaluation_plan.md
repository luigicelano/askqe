# Baseline Evaluation Plan for RAG Enhancement

**Purpose:** Establish current AskQE performance metrics to measure RAG enhancement improvements

**Date:** [Today's Date]
**Baseline Version:** Current AskQE (pre-RAG)

---

## Baseline Metrics to Capture

### 1. Question Quality (Desiderata)
- [ ] Answerability scores (% answerable questions)
- [ ] Diversity scores (cosine similarity, BERTScore)
- [ ] Readability scores (Flesch Reading Ease)
- [ ] Average questions per sentence
- [ ] Duplicate question rate

### 2. Answer Quality
- [ ] Answer consistency (Src vs MT agreement rate)
- [ ] SBERT cosine similarity (Src-MT answers)
- [ ] String comparison metrics (F1, EM, BLEU, chrF)
- [ ] Average answer length
- [ ] Unanswerable rate (empty/unclear answers)

### 3. Decision Performance
- [ ] Accept/Reject accuracy on synthetic errors
- [ ] Kendall's Tau correlation with severity
- [ ] Precision/Recall for error detection
- [ ] False positive rate (incorrectly rejecting good translations)
- [ ] False negative rate (incorrectly accepting bad translations)

### 4. Baseline QE Metrics (for comparison)
- [ ] xCOMET-QE scores
- [ ] BT-score
- [ ] MetricX scores (if available)

### 5. Efficiency Metrics
- [ ] Average latency per sentence (seconds)
- [ ] Cost per sentence (API calls)
- [ ] Total processing time for test set

### 6. Error Detection by Type
For each perturbation type, measure:
- [ ] Detection rate (% caught)
- [ ] Average mismatch score
- [ ] Decision accuracy

---

## Test Dataset Requirements

### Option 1: Use Existing BioMQM (Recommended for Quick Baseline)

**Pros:**
- Already has human annotations
- Natural errors (not synthetic)
- Can compare against paper results
- Fast to set up

**Cons:**
- Only biomedical domain
- Limited factual error examples

**Setup:**
```bash
# Use existing BioMQM dev set
input_data="biomqm/dev_with_backtranslation.jsonl"
# Should have ~500 examples
```

### Option 2: Create Factual Error Test Set (Better for RAG Evaluation)

**What you need:**
- 200-300 biomedical sentences
- Mix of correct and factually incorrect translations
- Ground truth labels for factual accuracy

**Error Types to Include:**
1. **Faithful but Factually Wrong** (RAG should catch these)
   - Correct translation of incorrect source fact
   - e.g., "Vaccine is 100% effective" → "Le vaccin est efficace à 100%"

2. **Translation Errors** (Current AskQE should catch these)
   - Standard MT errors (omission, alteration)
   - e.g., Number changes, negation flips

3. **Correct Examples** (Should accept)
   - Faithful and factually accurate

4. **Ambiguous Cases** (Edge cases)
   - Paraphrasing that changes nuance
   - Outdated but not wrong information

**Recommended Mix:**
- 100 correct examples (should accept)
- 50 faithful but factually wrong (RAG target)
- 50 translation errors (current AskQE should catch)
- 50 ambiguous/edge cases

### Option 3: Hybrid Approach (Recommended)

Use BioMQM for standard evaluation + Create small factual error set (100 examples) specifically for RAG comparison

---

## Baseline Evaluation Pipeline

### Step 1: Verify Current Installation

```bash
# Check all dependencies
cd /Users/lc/devel/askqe

# Verify Python environment
python --version  # Should be 3.8+

# Check required packages
pip list | grep -E "transformers|sentence-transformers|torch"

# Test models are accessible
python -c "from transformers import AutoModel; print('OK')"
```

### Step 2: Run Question Generation (if not already done)

```bash
# For BioMQM data
python biomqm/askqe/llama-70b.py \
  --input_path biomqm/dev_with_backtranslation.jsonl \
  --output_path baseline_results/qg_output.jsonl \
  --prompt atomic

# This generates questions from source sentences
```

### Step 3: Run Question Answering

```bash
# Answer questions using source
python QA/code/llama-70b.py \
  --input_path baseline_results/qg_output.jsonl \
  --output_path baseline_results/qa_source.jsonl \
  --sentence_type source

# Answer questions using backtranslated MT
python QA/code/llama-70b.py \
  --input_path baseline_results/qg_output.jsonl \
  --output_path baseline_results/qa_mt.jsonl \
  --sentence_type mt
```

### Step 4: Run Desiderata Evaluation

```bash
# Answerability
python evaluation/desiderata/q_answerability.py \
  --input baseline_results/qg_output.jsonl \
  --output baseline_results/answerability.jsonl

# Diversity
python evaluation/desiderata/i_diversity.py \
  --input baseline_results/qg_output.jsonl \
  --output baseline_results/diversity.jsonl

# Readability
python evaluation/desiderata/q_readability.py \
  --input baseline_results/qg_output.jsonl \
  --output baseline_results/readability.jsonl
```

### Step 5: Run Answer Comparison

```bash
# SBERT similarity
python evaluation/sbert/sbert.py \
  --input_src baseline_results/qa_source.jsonl \
  --input_mt baseline_results/qa_mt.jsonl \
  --output baseline_results/sbert_scores.jsonl

# String comparison
python evaluation/string-comparison/string_comparison.py \
  --input_src baseline_results/qa_source.jsonl \
  --input_mt baseline_results/qa_mt.jsonl \
  --output baseline_results/string_comparison.jsonl
```

### Step 6: Generate Decisions

```bash
# Apply decision rules
python biomqm/human_simulation/num_mismatch/decision_rule.py \
  --input_src baseline_results/qa_source.jsonl \
  --input_mt baseline_results/qa_mt.jsonl \
  --output baseline_results/decisions.jsonl \
  --threshold 5
```

### Step 7: Run Baseline QE Metrics

```bash
# xCOMET-QE
python biomqm/baselines/xcomet-qe/xcomet.py \
  --input biomqm/dev_with_backtranslation.jsonl \
  --output baseline_results/xcomet_baseline.jsonl

# BT-score
python biomqm/baselines/bt-score/run_bt.py \
  --input biomqm/dev_with_backtranslation.jsonl \
  --output baseline_results/btscore_baseline.jsonl
```

---

## Results Documentation Template

Create: `baseline_results/BASELINE_REPORT.md`

```markdown
# AskQE Baseline Evaluation Results

**Date:** [Date]
**Dataset:** BioMQM dev set
**System Version:** Pre-RAG enhancement
**Number of Examples:** [N]

## Question Quality

| Metric | Score | Notes |
|--------|-------|-------|
| Avg Questions/Sentence | X.X | |
| Answerability (%) | XX.X | |
| Diversity (cosine sim) | 0.XX | Lower = more diverse |
| Readability (Flesch) | XX.X | |
| Duplicate Rate (%) | X.X | |

## Answer Quality

| Metric | Source Answers | MT Answers | Notes |
|--------|---------------|------------|-------|
| Avg Answer Length | X.X words | X.X words | |
| Empty Answers (%) | X.X | X.X | |
| SBERT Similarity | - | 0.XX | Src vs MT |

## Decision Performance

| Metric | Score | Notes |
|--------|-------|-------|
| Kendall's Tau | 0.XX | Correlation with severity |
| Decision Accuracy (%) | XX.X | Accept/Reject correct |
| Precision | 0.XX | Correct rejections |
| Recall | 0.XX | Caught errors |
| F1 Score | 0.XX | |

## Answer Comparison

| Metric | Score | Notes |
|--------|-------|-------|
| F1 Score | 0.XX | Word overlap |
| Exact Match (%) | XX.X | Identical answers |
| BLEU | XX.X | |
| chrF | XX.X | |

## Baseline Comparisons

| System | Kendall's Tau | Decision Acc (%) |
|--------|---------------|------------------|
| AskQE (baseline) | 0.XX | XX.X |
| xCOMET-QE | 0.XX | XX.X |
| BT-score | 0.XX | XX.X |
| MetricX | 0.XX | XX.X |

## Error Detection by Type

| Error Type | Detection Rate (%) | Avg Mismatches | Notes |
|------------|-------------------|----------------|-------|
| Omission | XX.X | X.X | |
| Alteration | XX.X | X.X | |
| Addition | XX.X | X.X | |
| [Other types] | XX.X | X.X | |

## Efficiency

| Metric | Value | Notes |
|--------|-------|-------|
| Avg Latency/Sentence | X.X sec | |
| Total Processing Time | XX min | For N examples |
| API Cost/Sentence | $X.XX | |

## Failure Cases

Document 5-10 examples where current AskQE fails:
1. [Example with faithful but factually wrong translation]
2. [Example with missed error]
3. ...

## Notes & Observations

- [Any patterns noticed]
- [Limitations observed]
- [Ideas for RAG improvement]
```

---

## Automated Baseline Script

I'll create a script to automate this:

**File:** `run_baseline_evaluation.sh`

```bash
#!/bin/bash
# AskQE Baseline Evaluation Script
# Usage: ./run_baseline_evaluation.sh

set -e  # Exit on error

echo "Starting AskQE Baseline Evaluation..."
echo "Timestamp: $(date)"

# Configuration
INPUT_DATA="biomqm/dev_with_backtranslation.jsonl"
OUTPUT_DIR="baseline_results"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
RESULTS_DIR="${OUTPUT_DIR}/${TIMESTAMP}"

# Create output directory
mkdir -p ${RESULTS_DIR}

echo "Results will be saved to: ${RESULTS_DIR}"

# Step 1: Question Generation (if needed)
if [ ! -f "biomqm/askqe/askqe_qg.jsonl" ]; then
    echo "Step 1: Generating questions..."
    python biomqm/askqe/llama-70b.py \
        --input_path ${INPUT_DATA} \
        --output_path ${RESULTS_DIR}/qg_output.jsonl
else
    echo "Step 1: Using existing questions..."
    cp biomqm/askqe/askqe_qg.jsonl ${RESULTS_DIR}/qg_output.jsonl
fi

# Step 2: Question Answering
echo "Step 2: Running QA on source..."
# [Add QA command here - modify based on your setup]

echo "Step 2b: Running QA on MT..."
# [Add QA command here]

# Step 3: Desiderata Evaluation
echo "Step 3: Running desiderata evaluation..."
python evaluation/desiderata/q_answerability.py \
    --input ${RESULTS_DIR}/qg_output.jsonl \
    --output ${RESULTS_DIR}/answerability.jsonl

python evaluation/desiderata/i_diversity.py \
    --input ${RESULTS_DIR}/qg_output.jsonl \
    --output ${RESULTS_DIR}/diversity.jsonl

python evaluation/desiderata/q_readability.py \
    --input ${RESULTS_DIR}/qg_output.jsonl \
    --output ${RESULTS_DIR}/readability.jsonl

# Step 4: Answer Comparison
echo "Step 4: Computing answer similarity..."
python evaluation/sbert/sbert.py \
    --input_src ${RESULTS_DIR}/qa_source.jsonl \
    --input_mt ${RESULTS_DIR}/qa_mt.jsonl \
    --output ${RESULTS_DIR}/sbert_scores.jsonl

python evaluation/string-comparison/string_comparison.py \
    --input_src ${RESULTS_DIR}/qa_source.jsonl \
    --input_mt ${RESULTS_DIR}/qa_mt.jsonl \
    --output ${RESULTS_DIR}/string_comparison.jsonl

# Step 5: Decision Generation
echo "Step 5: Generating accept/reject decisions..."
python biomqm/human_simulation/num_mismatch/decision_rule.py \
    --input_src ${RESULTS_DIR}/qa_source.jsonl \
    --input_mt ${RESULTS_DIR}/qa_mt.jsonl \
    --output ${RESULTS_DIR}/decisions.jsonl

# Step 6: Baseline Metrics
echo "Step 6: Running baseline QE metrics..."
python biomqm/baselines/xcomet-qe/xcomet.py \
    --input ${INPUT_DATA} \
    --output ${RESULTS_DIR}/xcomet_baseline.jsonl

python biomqm/baselines/bt-score/run_bt.py \
    --input ${INPUT_DATA} \
    --output ${RESULTS_DIR}/btscore_baseline.jsonl

# Step 7: Generate Summary Report
echo "Step 7: Generating summary report..."
python scripts/generate_baseline_report.py \
    --results_dir ${RESULTS_DIR} \
    --output ${RESULTS_DIR}/BASELINE_REPORT.md

echo "Baseline evaluation complete!"
echo "Results saved to: ${RESULTS_DIR}"
echo "Review report at: ${RESULTS_DIR}/BASELINE_REPORT.md"
```

---

## Results Tracking Spreadsheet

Create: `baseline_results/baseline_tracking.csv`

```csv
Metric,Baseline_Value,RAG_Value,Improvement,Notes
Kendall_Tau,,,,"Correlation with human judgments"
Decision_Accuracy,,,,"Accept/Reject accuracy"
Precision,,,,"Correct rejections / total rejections"
Recall,,,,"Caught errors / total errors"
F1_Score,,,,"Harmonic mean P&R"
Answerability,,,,"% answerable questions"
Diversity,,,,"Lower = more diverse"
Avg_Latency_sec,,,,"Per sentence processing time"
Cost_per_sentence,,,,"API costs"
Factual_Error_Detection,,,,"NEW: RAG-specific metric"
False_Accept_Factual,,,,"Faithful but wrong, incorrectly accepted"
Evidence_Retrieval_Quality,,,,"NEW: RAG-specific metric"
```

---

## Python Script: Generate Baseline Report

Create: `scripts/generate_baseline_report.py`

```python
#!/usr/bin/env python3
"""
Generate baseline evaluation report from AskQE results
"""
import json
import argparse
from pathlib import Path
import numpy as np

def load_jsonl(filepath):
    """Load JSONL file"""
    data = []
    with open(filepath, 'r') as f:
        for line in f:
            data.append(json.loads(line))
    return data

def compute_answerability_stats(data):
    """Compute answerability statistics"""
    scores = [entry.get('answerability_avg', 0) for entry in data]
    return {
        'mean': np.mean(scores),
        'std': np.std(scores),
        'min': np.min(scores),
        'max': np.max(scores)
    }

def compute_diversity_stats(data):
    """Compute diversity statistics"""
    cosine_sims = [entry.get('cosine_similarity', 0) for entry in data]
    return {
        'mean_cosine_sim': np.mean(cosine_sims),
        'std_cosine_sim': np.std(cosine_sims)
    }

def compute_decision_stats(data, ground_truth=None):
    """Compute decision accuracy statistics"""
    decisions = [entry.get('decision', 'unknown') for entry in data]
    accept_count = decisions.count('accept')
    reject_count = decisions.count('reject')

    stats = {
        'total': len(decisions),
        'accept': accept_count,
        'reject': reject_count,
        'accept_rate': accept_count / len(decisions) if decisions else 0
    }

    # If ground truth available, compute accuracy
    if ground_truth:
        correct = sum(1 for d, gt in zip(decisions, ground_truth) if d == gt)
        stats['accuracy'] = correct / len(decisions) if decisions else 0

    return stats

def generate_report(results_dir, output_path):
    """Generate baseline report"""
    results_dir = Path(results_dir)

    # Load results
    answerability = load_jsonl(results_dir / 'answerability.jsonl')
    diversity = load_jsonl(results_dir / 'diversity.jsonl')
    decisions = load_jsonl(results_dir / 'decisions.jsonl')

    # Compute statistics
    ans_stats = compute_answerability_stats(answerability)
    div_stats = compute_diversity_stats(diversity)
    dec_stats = compute_decision_stats(decisions)

    # Generate markdown report
    report = f"""# AskQE Baseline Evaluation Report

Generated: {Path.ctime(Path.now())}
Dataset: BioMQM dev set
Examples: {dec_stats['total']}

## Question Quality

| Metric | Value | StdDev |
|--------|-------|--------|
| Answerability (%) | {ans_stats['mean']:.2f} | {ans_stats['std']:.2f} |
| Diversity (cosine) | {div_stats['mean_cosine_sim']:.4f} | {div_stats['std_cosine_sim']:.4f} |

## Decision Statistics

| Metric | Value |
|--------|-------|
| Total Examples | {dec_stats['total']} |
| Accepted | {dec_stats['accept']} ({dec_stats['accept_rate']*100:.1f}%) |
| Rejected | {dec_stats['reject']} ({(1-dec_stats['accept_rate'])*100:.1f}%) |

## Next Steps

1. Run RAG-enhanced evaluation
2. Compare against these baseline metrics
3. Document improvements in factual error detection
"""

    # Save report
    with open(output_path, 'w') as f:
        f.write(report)

    print(f"Report generated: {output_path}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--results_dir', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()

    generate_report(args.results_dir, args.output)
```

---

## Immediate Next Steps

1. **Verify Current Setup**
   ```bash
   cd /Users/lc/devel/askqe
   ls biomqm/dev_with_backtranslation.jsonl  # Check data exists
   ```

2. **Check What's Already Run**
   ```bash
   ls biomqm/askqe/  # See if QG already done
   ls biomqm/human_simulation/  # See if QA already done
   ```

3. **Create Baseline Directory**
   ```bash
   mkdir -p baseline_results
   ```

4. **Choose Baseline Approach**
   - Quick: Use existing BioMQM results if available
   - Thorough: Re-run full pipeline with tracking

5. **Document Current State**
   - Create `baseline_results/CURRENT_STATE.md`
   - Note what files exist, what needs to be run

---

## Success Criteria

✅ **Baseline is complete when you have:**
- [ ] Documented current AskQE performance metrics
- [ ] Saved all evaluation outputs in `baseline_results/`
- [ ] Generated BASELINE_REPORT.md with key numbers
- [ ] Identified 10-20 failure cases (faithful but factually wrong)
- [ ] Baseline tracking spreadsheet set up for comparison
- [ ] All results committed to git with tag `v1.0-baseline`

---

## After Baseline is Established

You'll be ready to:
1. Implement RAG enhancement
2. Run same evaluation on RAG version
3. Fill in "RAG_Value" column in tracking spreadsheet
4. Calculate improvements
5. Demonstrate in paper: "RAG improved factual error detection by X%"

This baseline is your **proof point** for the RAG enhancement's value.
