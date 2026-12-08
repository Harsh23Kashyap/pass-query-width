import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import pass1d as p  # noqa: E402


def test_full_rate_is_exact():
    rng = np.random.default_rng(0)
    a = rng.exponential(3.0, 5000)
    q = p.random_queries(len(a), 200, rng)
    truth = p.true_sums(a, q)
    b = p.equal_depth_bounds(len(a), 8)
    s = p.stratified(a, b, 1.0, rng)
    assert np.allclose(p.strata_estimates(s, q), truth)
    est, _ = p.pass_estimates(a, b, s, q)
    assert np.allclose(est, truth)
    assert np.allclose(p.uniform_estimates(a, q, 1.0, rng), truth)


def test_leaf_aligned_query_is_exact_in_pass():
    rng = np.random.default_rng(1)
    a = rng.exponential(3.0, 4000)
    b = p.equal_depth_bounds(len(a), 4)
    s = p.stratified(a, b, 0.05, rng)
    q = np.array([[b[1], b[3]]])
    est, exact = p.pass_estimates(a, b, s, q)
    assert np.allclose(est, p.true_sums(a, q))
    assert np.allclose(exact, est)


def test_adp_returns_k_leaves_covering_all_rows():
    rng = np.random.default_rng(2)
    a = np.concatenate([rng.exponential(1.0, 3000), rng.exponential(20.0, 1000)])
    b = p.adp_bounds(a, 8, 800, rng)
    assert b[0] == 0 and b[-1] == len(a)
    assert 2 <= len(b) - 1 <= 8
    assert np.all(np.diff(b) > 0)


def test_width_queries_respect_range():
    rng = np.random.default_rng(3)
    q = p.random_queries(10000, 500, rng, width=(100, 200))
    w = q[:, 1] - q[:, 0]
    assert w.min() >= 100 and w.max() <= 200 and q[:, 1].max() <= 10000


def test_extension_runner_refuses_without_seal(tmp_path):
    import run_extension
    with pytest.raises(SystemExit):
        run_extension.require_seal(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    import run_extension
    out = tmp_path / "x.json"
    out.write_text("{}")
    with pytest.raises(FileExistsError):
        run_extension.write_once(str(out), {"a": 1})
