"""Independent small-case checks of the transition definitions and exact null."""
import itertools, json, unittest
from collections import defaultdict
import numpy as np
from scipy.stats import ttest_1samp
from transition_core import (observed_counts, run_blocks, expected_counts,
    expectation_for_counts, completion_counts, sample_run_order, e_origins,
    row_probabilities, signflip_max_t, metric_vector)

class TransitionTests(unittest.TestCase):
    def test_missing_breaks_and_no_self_edges(self):
        x = np.array([2,2,4,4,-1,2,2,0,4])
        m = observed_counts(x)
        self.assertEqual(m.sum(), 3)
        self.assertEqual(m[2,4], 1)
        self.assertEqual(m[2,0], 1)
        self.assertEqual(m[0,4], 1)
        self.assertTrue(np.array_equal(np.diag(m), np.zeros(5)))
        self.assertEqual([b.tolist() for b in run_blocks(x)], [[2,4],[2,0,4]])
        self.assertAlmostEqual(expected_counts(x).sum(), 3)

    def test_trials_must_not_be_joined(self):
        trials = [np.array([2,2,4]), np.array([2,0,0])]
        proper = sum((observed_counts(t) for t in trials), np.zeros((5,5),int))
        wrong = observed_counts(np.concatenate(trials))
        self.assertEqual(wrong[4,2], 1)
        self.assertEqual(proper[4,2], 0)

    def test_exact_dp_against_all_valid_words_up_to_length_seven(self):
        # Exhaustive enumeration independent of the recurrence.
        grouped = {}
        words = [()]
        for length in range(1,8):
            words = [w+(s,) for w in words for s in range(5) if not w or w[-1] != s]
            for word in words:
                key = tuple(np.bincount(word, minlength=5))
                if key not in grouped: grouped[key] = [0, np.zeros((5,5), dtype=int)]
                grouped[key][0] += 1
                for a,b in zip(word[:-1],word[1:]): grouped[key][1][a,b] += 1
        for counts,(n,sums) in grouped.items():
            z, exact_sums = completion_counts(counts,-1)
            self.assertEqual(z,n,counts)
            np.testing.assert_array_equal(np.array(exact_sums).reshape(5,5),sums)
            np.testing.assert_allclose(expectation_for_counts(counts),sums/n,atol=1e-14)

    def test_sampler_preserves_counts_and_no_self(self):
        rng = np.random.default_rng(58)
        counts = (2,1,3,1,2)
        for _ in range(100):
            s = sample_run_order(counts,rng)
            np.testing.assert_array_equal(np.bincount(s,minlength=5),counts)
            self.assertTrue(np.all(s[1:] != s[:-1]))

    def test_origins_include_censored_segments(self):
        x = np.array([4,4,2,4,-1,4,0,4])
        np.testing.assert_array_equal(e_origins(x),[1,0,1,0,1,1])
        m = observed_counts(x)
        self.assertEqual(e_origins(x)[:4].sum(),m[:,4].sum())

    def test_undefined_is_nan(self):
        m = observed_counts(np.array([2,2,2]))
        self.assertTrue(np.isnan(row_probabilities(m)).all())
        self.assertTrue(np.isnan(metric_vector(m,expected_counts(np.array([2,2,2])))).all())

    def test_t_and_adjustment(self):
        rng = np.random.default_rng(99)
        x = rng.normal(size=(40,4))+[0,0.2,0.3,-0.2]
        t,p,adj,null = signflip_max_t(x,4000,np.random.default_rng(2))
        np.testing.assert_allclose(t,ttest_1samp(x,0,axis=0).statistic,atol=1e-12)
        self.assertTrue(np.all(adj >= p))
        self.assertTrue(np.all((p>0)&(p<=1)))
        self.assertEqual(len(null),4000)

if __name__ == "__main__": unittest.main(verbosity=2)
