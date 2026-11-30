#!/usr/bin/env python3
"""Unit tests for Phase 2 datum assembly (build_datums).

Run: .venv/bin/python harness/test_train_loop.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train_loop  # noqa: E402
from train_loop import build_datums  # noqa: E402


def _sample(tokens, reward, logprobs=None):
    return {"tokens": tokens,
            "logprobs": logprobs if logprobs is not None
            else [-0.5] * len(tokens),
            "reward": reward}


def _group(prompt, samples):
    return {"prompt_tokens": prompt, "samples": samples}


def _inputs(datum):
    """Extract plain lists from a Datum for assertions."""
    chunk = datum.model_input.chunks[0]
    inp = list(chunk.tokens)
    lfi = datum.loss_fn_inputs
    return {
        "input": inp,
        "keys": sorted(lfi.keys()),
        "target": lfi["target_tokens"].to_torch().tolist(),
        "logprobs": lfi["logprobs"].to_torch().tolist(),
        "advantages": lfi["advantages"].to_torch().tolist(),
    }


def test_frontier_filter_drops_constant_groups():
    groups = [
        _group([1, 2], [_sample([3], 1.0), _sample([4], 1.0)]),  # constant
        _group([5], [_sample([6], 1.0), _sample([7], 0.0)]),     # frontier
    ]
    datums, stats = build_datums(groups)
    assert stats["groups_frontier"] == 1, stats
    assert len(datums) == 2, len(datums)
    print("PASS frontier filter drops constant-reward groups")


def test_advantages_are_group_centered():
    groups = [_group([9], [_sample([1], 1.0), _sample([2], 0.0),
                           _sample([3], 1.0), _sample([4], 0.0)])]
    datums, _ = build_datums(groups)
    advs = sorted(_inputs(d)["advantages"][-1] for d in datums)
    assert advs == [-0.5, -0.5, 0.5, 0.5], advs
    print("PASS advantages are reward - group mean")


def test_datum_shapes_and_shifts():
    # prompt [10, 11], completion [20, 21, 22] with distinct logprobs
    groups = [_group([10, 11],
                     [_sample([20, 21, 22], 1.0,
                              logprobs=[-0.1, -0.2, -0.3]),
                      _sample([30], 0.0)])]
    datums, _ = build_datums(groups)
    d = _inputs(datums[0])
    # full = [10, 11, 20, 21, 22]; input drops last, target drops first
    assert d["input"] == [10, 11, 20, 21], d["input"]
    assert d["target"] == [11, 20, 21, 22], d["target"]
    # logprobs/advantages align to targets: prompt positions are
    # 0.0/0.0/0.0; the first completion token (20) carries its sampled
    # logprob and the trajectory advantage (1.0 - 0.5 = 0.5)
    assert all(abs(a - b) < 1e-6 for a, b in
               zip(d["logprobs"], [0.0, -0.1, -0.2, -0.3])), d["logprobs"]
    assert all(abs(a - b) < 1e-6 for a, b in
               zip(d["advantages"], [0.0, 0.5, 0.5, 0.5])), d["advantages"]
    # Server contract: importance_sampling takes exactly these three keys
    assert d["keys"] == ["advantages", "logprobs", "target_tokens"], d["keys"]
    n = len(d["input"])
    assert all(len(d[k]) == n for k in
               ("target", "logprobs", "advantages"))
    print("PASS datum shapes, right-shift, and per-token fields")


def test_bad_samples_skipped():
    groups = [_group([1], [
        _sample([], 1.0),                                # empty completion
        _sample([5, 6], 0.0, logprobs=[-0.1]),          # logprob mismatch
        _sample([7], 0.5),                              # good
        _sample([8], 1.0),                              # good
    ])]
    datums, stats = build_datums(groups)
    assert stats["skipped_bad"] == 2, stats
    assert len(datums) == 2, len(datums)
    print("PASS empty / logprob-mismatched samples are skipped")


def test_all_constant_is_empty_not_fatal():
    groups = [_group([1], [_sample([2], 0.0), _sample([3], 0.0)])]
    datums, stats = build_datums(groups)
    assert datums == [] and stats["groups_frontier"] == 0, stats
    print("PASS all-constant batch yields zero datums (no-signal path)")


def test_batch_persistence_roundtrip_and_staleness():
    import tempfile
    groups = [_group([10, 11], [_sample([20], 1.0),
                                _sample([21], 0.0)])]
    stats = {"groups_in": 1, "datums": 2}
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "batch_gen1.json"
        assert train_loop.load_batch(p, "base") is None  # missing
        train_loop.save_batch(p, "base", groups, stats)
        loaded = train_loop.load_batch(p, "base")
        assert loaded is not None
        g2, s2 = loaded
        assert g2 == groups and s2 == stats
        # a batch from a different incumbent is stale: never reused
        assert train_loop.load_batch(p, "g1s0.6") is None
    print("PASS batch persistence round-trip + stale-incumbent rejection")


def test_datums_rebuild_is_deterministic_under_cap():
    # 10 frontier groups x 2 samples = 20 datums; force cap to 16.
    groups = [_group([100 + i], [_sample([200 + i], 1.0),
                                 _sample([300 + i], 0.0)])
              for i in range(10)]
    old = (train_loop.CONFIG["max_steps_per_generation"],
           train_loop.CONFIG["minibatch_datums"])
    train_loop.CONFIG["max_steps_per_generation"] = 1
    train_loop.CONFIG["minibatch_datums"] = 16
    try:
        d1, s1 = train_loop.datums_from_groups(groups, 3)
        d2, s2 = train_loop.datums_from_groups(groups, 3)
    finally:
        (train_loop.CONFIG["max_steps_per_generation"],
         train_loop.CONFIG["minibatch_datums"]) = old
    assert len(d1) == 16 and s1["datums_capped_to"] == 16, s1
    t1 = [d.loss_fn_inputs["target_tokens"].to_torch().tolist()
          for d in d1]
    t2 = [d.loss_fn_inputs["target_tokens"].to_torch().tolist()
          for d in d2]
    assert t1 == t2, "rebuild from persisted groups must be identical"
    print("PASS datum rebuild from groups is deterministic under the cap")


if __name__ == "__main__":
    test_frontier_filter_drops_constant_groups()
    test_advantages_are_group_centered()
    test_datum_shapes_and_shifts()
    test_bad_samples_skipped()
    test_all_constant_is_empty_not_fatal()
    test_batch_persistence_roundtrip_and_staleness()
    test_datums_rebuild_is_deterministic_under_cap()
    print("ALL DATUM TESTS PASS")
