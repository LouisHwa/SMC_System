"""
Training of one Bi-LSTM run (Section 3.4.4).

Every source of randomness comes from the seed: the initial weights, dropout
and the batch order (CPU only, deterministic algorithms, one thread). Plain
BCE loss (mean over the batch, no class weighting), Adam. Weights are updated
on the train orders only. After each epoch the train and validation losses are
measured the same way, in eval mode (no dropout) over the full set. Early
stopping: only a strictly lower validation loss is an improvement; training
stops after `patience` epochs without one, or at max_epochs, and the weights
of the best epoch are restored.

Run 2: start_model can set the dense layer's bias to a given value after the
model is built (ln(train wins / train losses)). It is written in place and
draws nothing from the random generator, so every other starting weight, the
dropout masks and the batch order follow the same random stream as run 1.
With init_bias=None the run is exactly run 1. Epoch 0 (before any training)
can be logged; it is never a candidate for the best epoch.
"""

import copy
import math
import random

import numpy as np
import torch
from torch import nn

from layer2.bilstm.model import BiLSTMFilter

LOSS = nn.BCELoss()                                     # mean over the batch, no class weights


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)


def train_epoch(model, optimiser, data, batch, generator):
    """One pass over the train orders in a seeded random order; updates the weights."""
    seq, static, label = data
    model.train()
    order = torch.randperm(len(label), generator=generator)
    for start in range(0, len(label), batch):
        idx = order[start:start + batch]
        optimiser.zero_grad()
        loss = LOSS(model(seq[idx], static[idx]), label[idx])
        loss.backward()
        optimiser.step()


@torch.no_grad()
def eval_loss(model, data):
    seq, static, label = data
    model.eval()
    return LOSS(model(seq, static), label).item()


@torch.no_grad()
def predict(model, data):
    seq, static, _ = data
    model.eval()
    return model(seq, static).double().numpy()


class EarlyStopping:
    def __init__(self, patience):
        self.patience, self.best_loss, self.best_epoch, self.waited = patience, math.inf, None, 0

    def step(self, epoch, loss):
        """Record one epoch's validation loss; True when training should stop."""
        if loss < self.best_loss:                       # strictly lower: a tie is not an improvement
            self.best_loss, self.best_epoch, self.waited = loss, epoch, 0
            return False
        self.waited += 1
        return self.waited >= self.patience


def start_bias(label):
    """ln(wins / losses) of the given labels."""
    wins = int(sum(float(y) for y in label))
    return math.log(wins / (len(label) - wins))


def start_model(seed, p, init_bias=None):
    """Seed everything and build the model as in run 1; with init_bias, then overwrite
    the dense bias in place (no random draw)."""
    set_seed(seed)
    model = BiLSTMFilter(p["hidden"], p["layers"], p["dropout"])
    if init_bias is not None:
        with torch.no_grad():
            model.dense.bias.fill_(init_bias)
    return model


def mean_p(model, data):
    return float(predict(model, data).mean())


def train_seed(seed, train, val, p, init_bias=None, details=None):
    """p: hidden, layers, dropout, lr, batch, max_epochs, patience.

    details: if a list is given, one row per epoch from epoch 0 (before training) is
    appended: (epoch, train_loss, val_loss, mean P(win) on train, mean P(win) on validation).
    Returns (model with the best epoch's weights, log [(epoch, train_loss, val_loss)] from
    epoch 1, best_epoch, best_val_loss, stop_epoch).
    """
    model = start_model(seed, p, init_bias)
    optimiser = torch.optim.Adam(model.parameters(), lr=p["lr"])
    generator = torch.Generator().manual_seed(seed)
    stopper, log, best_state = EarlyStopping(p["patience"]), [], None
    if details is not None:                             # epoch 0: logged only, never the best epoch
        details.append((0, eval_loss(model, train), eval_loss(model, val), mean_p(model, train), mean_p(model, val)))
    for epoch in range(1, p["max_epochs"] + 1):
        train_epoch(model, optimiser, train, p["batch"], generator)
        train_loss, val_loss = eval_loss(model, train), eval_loss(model, val)
        log.append((epoch, train_loss, val_loss))
        if details is not None:
            details.append((epoch, train_loss, val_loss, mean_p(model, train), mean_p(model, val)))
        stop = stopper.step(epoch, val_loss)
        if stopper.best_epoch == epoch:
            best_state = copy.deepcopy(model.state_dict())
        if stop:
            break
    model.load_state_dict(best_state)
    return model, log, stopper.best_epoch, stopper.best_loss, epoch
