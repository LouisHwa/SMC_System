"""
Algorithm 3.7: the Bi-LSTM filter (Section 3.4.4, Table 3.2).

A bidirectional LSTM reads the 20 x 3 cross-market sequence. Its final forward
state and final backward state are joined into 2 x hidden values, the 4
static values are added (36 with hidden = 16), then dropout, one dense layer
and a sigmoid give P(win).
"""

import torch
from torch import nn

from layer1.scripts.params import DROPOUT, HIDDEN, NUM_LAYERS


class BiLSTMFilter(nn.Module):
    def __init__(self, hidden=HIDDEN, layers=NUM_LAYERS, dropout=DROPOUT, n_channels=3, n_static=4):
        super().__init__()
        self.lstm = nn.LSTM(n_channels, hidden, layers, batch_first=True, bidirectional=True)
        self.dropout = nn.Dropout(dropout)
        self.dense = nn.Linear(2 * hidden + n_static, 1)

    def forward(self, seq, static):
        _, (h_n, _) = self.lstm(seq)
        h = torch.cat([h_n[-2], h_n[-1]], dim=1)         # final forward state, final backward state
        x = self.dropout(torch.cat([h, static], dim=1))
        return torch.sigmoid(self.dense(x)).squeeze(1)  # P(win)


def weight_count(model):
    return sum(p.numel() for p in model.parameters())
