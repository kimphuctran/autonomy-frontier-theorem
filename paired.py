"""Reproduce the two paired-observation stress tests with scikit-learn 1.8.0.

Stefan Aeberhard and M. Forina (1992), Wine, UCI Machine Learning Repository.
https://doi.org/10.24432/C5PC7J (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
E. Alpaydin and C. Kaynak (1998), Optical Recognition of Handwritten Digits, UCI.
https://doi.org/10.24432/C50P49 (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
Both loaders use local scikit-learn copies. No raw observations are exported.
Chemistry and cultivar labels are observed. Availability, charges and caps are hypothetical.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import linprog
from sklearn.datasets import load_wine, load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold


def estimate(z, pos, state, idx, smooth):
    """State by bin by binary readout. Half-count in each joint cell for training."""
    cell = state * 6 + z * 2 + pos
    hist = np.bincount(cell[idx], minlength=12).reshape(2, 3, 2) + smooth
    return hist / hist.sum(axis=(1, 2), keepdims=True)


def product(joint):
    """Same marginals within each state, removing within-state dependence."""
    return joint.sum(axis=1, keepdims=True) * joint.sum(axis=2, keepdims=True)


def rates(joint):
    """Direct, probe/negative-only, probe/positive-only weights per bin."""
    negative, positive = joint[:, :, 0], joint[:, :, 1]
    mass = negative + positive
    u = np.column_stack((mass, negative, positive))
    j = np.column_stack((0*mass, mass, mass))
    return u, j


def fit(joint, eta, b0, b1, k):
    # The other deterministic post-probe policies (always/never) are dominated.
    u, j = rates(joint)
    A = np.vstack([np.tile(np.eye(3), (1, 3)), u[1] + k*j[1], j])
    rhs = np.r_[np.ones(3), eta, b0, b1]
    res = linprog(-u[0], A_ub=A, b_ub=rhs, method="highs")
    if not res.success:
        raise RuntimeError(res.message)
    assert np.max(A @ res.x - rhs) <= 1e-8
    return res.x


def evaluate(joint, decision, k):
    u, j = rates(joint)
    useful, err = u @ decision
    j0, j1 = j @ decision
    return np.array([useful, err, j0, j1, err + k*j1])


def wine_splits():
    wine = load_wine()
    phenol = wine.data[:, wine.feature_names.index("total_phenols")]
    flav = wine.data[:, wine.feature_names.index("flavanoids")]
    state = (wine.target != 0).astype(int)
    assert tuple(np.bincount(state)) == (59,119)
    folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=1931)
    for fold,(train, test) in enumerate(folds.split(wine.data, wine.target)):
        assert not np.intersect1d(train,test).size
        z = np.searchsorted(np.quantile(phenol[train], [1/3,2/3]), phenol, side="right")
        pos = (flav >= np.quantile(flav[train], 2/3)).astype(int)
        yield fold,z,pos,state,train,test


def digit_splits():
    """Both recognisers and score thresholds are fitted outside the policy and test folds."""
    digits = load_digits()
    images = digits.images / 16.
    state = digits.target % 2
    assert tuple(np.bincount(state)) == (891,906)
    assert np.unique(digits.data,axis=0).shape[0] == 1797
    splitter = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=1931)
    tests = [idx for _,idx in splitter.split(digits.data, digits.target)]
    for fold,test in enumerate(tests):
        calibrate = tests[5*(fold//5)+(fold+1)%5]
        learn = np.setdiff1d(np.arange(len(state)),np.r_[test,calibrate])
        assert len(learn)+len(test)+len(calibrate) == len(state)
        def score(view):
            x = view.reshape(len(state),32)
            clf = LogisticRegression(C=1.,solver='lbfgs',max_iter=1000,tol=1e-8)
            clf.fit(x[learn],state[learn])
            return clf.predict_proba(x)[:,0]
        left = score(images[:,:,:4])
        z = np.searchsorted(np.quantile(left[learn],[1/3,2/3]),left,side='right')
        pos = (score(images[:,:,4:]) >= .5).astype(int)
        yield fold,z,pos,state,calibrate,test


def experiment(splits):
    records = {}
    b0, b1, k = .50, .40, .02
    for fold,z,pos,state,train,test in splits:
        fit_joint = estimate(z, pos, state, train, .5)
        held = estimate(z, pos, state, test, 0.)
        # Each sample contributes once per repetition to each relevant state rate.
        freq = np.bincount(state[test])/np.bincount(state)
        weights = freq[[0,1,0,1,1]]
        for eta in (.05,.10):
            for name,model in [("direct",fit_joint),("pooled",product(fit_joint)),
                               ("conditional",fit_joint)]:
                d = fit(model,eta,0 if name=="direct" else b0,b1,k)
                train_cost = evaluate(model, d, k)[-1]
                observed = evaluate(held,d,k)
                decorrelated = evaluate(product(held), d, k)
                row = records.setdefault((eta,name),np.zeros((20,7)))
                row[fold//5] += np.r_[train_cost/5,weights*observed,freq[1]*decorrelated[-1]]
    return records


def save(name, splits):
    with Path(__file__).with_name(name).open('w',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['eta','policy','mean_fit_cost','held_U0','held_U1','held_J0',
                         'held_J1','held_cost','held_product_cost','min_cost','max_cost',
                         'n_repetitions_over_eta'])
        for (eta,name),reps in experiment(splits).items():
            costs=reps[:,5]
            writer.writerow([eta,name,*np.round(np.r_[reps.mean(axis=0),min(costs),max(costs)],8),
                             int(np.sum(costs>eta+1e-10))])


if __name__ == "__main__":
    save('paired.csv', wine_splits())
    save('digits.csv', digit_splits())
