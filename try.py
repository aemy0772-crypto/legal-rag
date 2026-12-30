import sys

from hybrid import semantic_search

top = semantic_search(" ".join(sys.argv[1:]), 20)
print("rank of 162:", top.index(162) + 1 if 162 in top else None)
print("top5:", top[:5])