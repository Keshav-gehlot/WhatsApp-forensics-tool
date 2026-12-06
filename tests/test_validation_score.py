"""Hand-computed checks for validation/score.py (the paper's matching rules)."""
import pytest

from validation.score import cluster_bootstrap, kendall_distance, score, wilson


def g(marker, ts, text=None, sender="A", chat="c1"):
    return {"marker": marker, "text": text or marker, "sender": sender, "chat": chat, "ts": ts}


GT = [g("m1", 10), g("m2", 20), g("m3", 30), g("m4", 40)]


def test_all_categories_counted_once():
    reports = [
        dict(GT[0]),                          # exact
        dict(GT[1], sender="B"),              # partial (wrong sender)
        dict(GT[0]),                          # duplicate of m1
        {"marker": "zz", "text": "x", "sender": "A", "chat": "c1", "ts": 1},  # false
        {"marker": "m3", "inconclusive": True},
    ]
    s = score(GT, reports)
    assert (s["exact"], s["partial"], s["duplicates"], s["false_recoveries"], s["inconclusive"]) == (1, 1, 1, 1, 1)
    assert s["conclusive_reports"] == 4
    assert s["recall_exact"] == 1 / 4 and s["recall_with_partial"] == 2 / 4
    assert s["precision_exact"] == 1 / 4 and s["precision_with_partial"] == 2 / 4
    assert s["duplicate_rate"] == 1 / 4 and s["false_discovery_rate"] == 1 / 4
    assert s["field_accuracy"] == {"text": 1.0, "sender": 0.5, "chat": 1.0, "ts": 1.0}
    assert s["inconclusive_coverage"] == 1 / 4
    assert s["accuracy_conditional"] == 1 / 2 and s["accuracy_unconditional"] == 1 / 4


def test_timestamp_off_by_one_second_is_partial():
    s = score(GT, [dict(GT[0], ts=11)])
    assert (s["exact"], s["partial"]) == (0, 1)


def test_inconclusive_then_conclusive_counts_as_match_not_inconclusive():
    s = score(GT, [{"marker": "m1", "inconclusive": True}, dict(GT[0])])
    assert s["inconclusive"] == 0 and s["exact"] == 1


def test_inconclusive_reports_not_in_precision_denominator():
    s = score(GT, [dict(GT[0]), {"marker": "m2", "inconclusive": True}])
    assert s["precision_exact"] == 1.0


def test_duplicate_markers_in_ground_truth_rejected():
    with pytest.raises(ValueError):
        score([g("m1", 1), g("m1", 2)], [])


def test_kendall_perfect_reversed_and_ties():
    by = {x["marker"]: x for x in GT}
    assert kendall_distance(by, ["m1", "m2", "m3", "m4"]) == (0.0, 0)
    assert kendall_distance(by, ["m4", "m3", "m2", "m1"]) == (1.0, 0)
    assert kendall_distance(by, ["m2", "m1", "m3", "m4"]) == (1 / 6, 0)
    tied = {"a": g("a", 5), "b": g("b", 5), "c": g("c", 9)}
    assert kendall_distance(tied, ["c", "a", "b"]) == (1.0, 1)  # (a,b) excluded
    assert kendall_distance(by, ["m1"]) == (None, 0)


def test_wilson_known_values():
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and abs(hi - 0.27753) < 1e-4
    lo, hi = wilson(5, 10)
    assert abs(lo - 0.23659) < 1e-4 and abs(hi - 0.76341) < 1e-4


def test_cluster_bootstrap_contains_pooled_and_is_seeded():
    runs = [(8, 10), (6, 10), (9, 10), (7, 10)]
    a = cluster_bootstrap(runs, reps=2000, seed=1)
    assert a == cluster_bootstrap(runs, reps=2000, seed=1)
    assert a[0] <= 0.75 <= a[1] and a[0] >= 0.6 and a[1] <= 0.9
    assert cluster_bootstrap([(5, 10), (5, 10)], reps=200) == (0.5, 0.5)
