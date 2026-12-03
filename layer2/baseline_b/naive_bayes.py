"""
Baseline B model: categorical Naive Bayes on X1 and X2 (Section 3.5.2),
written out by hand with exact fractions.

fit counts the train orders. With W wins, L losses, N = W + L and alpha:
    P(win)          = W / N                       (prior learned from the data)
    P(X1 = v | win) = (count + alpha) / (W + 4 alpha)
    P(X2 = v | win) = (count + alpha) / (W + 2 alpha)
and the same for losses. P(win | X1, X2) is the win product divided by the
sum of the win and loss products. An order is accepted when P(win) >= threshold.
measures gives the validation scores: a positive is a win, a predicted
positive is an accepted order; AUROC counts a tied (win, loss) pair as half.
"""

from fractions import Fraction

from layer2.baseline_b.features import X1_CLASSES, X2_CLASSES

WIN, LOSS = 1, 0
ACCEPT, REJECT = "ACCEPT", "REJECT"


def fit(rows, alpha):
    """rows: [(X1, X2, label)]. Returns the fitted model (counts and exact probabilities)."""
    n = {WIN: 0, LOSS: 0}
    c1 = {y: dict.fromkeys(X1_CLASSES, 0) for y in n}
    c2 = {y: dict.fromkeys(X2_CLASSES, 0) for y in n}
    for a, b, y in rows:
        n[y] += 1
        c1[y][a] += 1
        c2[y][b] += 1
    total = n[WIN] + n[LOSS]
    return {
        "alpha": alpha, "n": n, "x1_counts": c1, "x2_counts": c2,
        "prior": {y: Fraction(n[y], total) for y in n},
        "p_x1": {y: {v: Fraction(c1[y][v] + alpha, n[y] + alpha * len(X1_CLASSES)) for v in X1_CLASSES} for y in n},
        "p_x2": {y: {v: Fraction(c2[y][v] + alpha, n[y] + alpha * len(X2_CLASSES)) for v in X2_CLASSES} for y in n},
    }


def p_win(model, a, b):
    joint = {y: model["prior"][y] * model["p_x1"][y][a] * model["p_x2"][y][b] for y in (WIN, LOSS)}
    return joint[WIN] / (joint[WIN] + joint[LOSS])


def decide(p, threshold):
    return ACCEPT if p >= threshold else REJECT


def table(model, threshold):
    """The 8 rows X1 x X2 -> (X1, X2, P(win), decision)."""
    return [(a, b, p_win(model, a, b), decide(p_win(model, a, b), threshold)) for a in X1_CLASSES for b in X2_CLASSES]


def measures(scored, threshold):
    """scored: [(P(win), label)]. Exact scores; a ratio with a zero denominator is None."""
    def ratio(x, y):
        return Fraction(x, y) if y else None

    acc = [y for p, y in scored if p >= threshold]
    tp, fp = sum(acc), len(acc) - sum(acc)
    wins = sum(y for _, y in scored)
    fn, tn = wins - tp, len(scored) - wins - fp
    precision, recall = ratio(tp, tp + fp), ratio(tp, wins)
    if precision is None or recall is None:
        f1 = None
    elif precision + recall == 0:
        f1 = Fraction(0)
    else:
        f1 = 2 * precision * recall / (precision + recall)
    win_p = [p for p, y in scored if y == WIN]
    loss_p = [p for p, y in scored if y == LOSS]
    pairs = sum(Fraction(1) if w > l else Fraction(1, 2) if w == l else Fraction(0) for w in win_p for l in loss_p)
    return {
        "accepted": len(acc), "rejected": len(scored) - len(acc), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accepted_win_rate": ratio(tp, len(acc)), "overall_win_rate": ratio(wins, len(scored)),
        "precision": precision, "recall": recall, "f1": f1,
        "auroc": pairs / (len(win_p) * len(loss_p)) if win_p and loss_p else None,
    }
