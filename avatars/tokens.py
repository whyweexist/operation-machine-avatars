"""Rough token estimate: 1.3 tokens per word, rounded up per message."""

import math


def count_tokens(messages):
    total = 0
    for message in messages:
        total += math.ceil(len(message.split()) * 1.3)
    return total
