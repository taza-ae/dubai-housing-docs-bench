# %% [markdown]
# # Dubai housing documents: first look
#
# 600 synthetic tenancy contracts, rent receipts, utility bills, service-charge notices and cheques in English and
# Arabic, with the right value of every field. Made by [Taza](https://taza.ae/) to test document-reading models.
# Everything on them is invented and every page is stamped SPECIMEN.
#
# GitHub, with the scorer and the generator:
# [taza-ae/dubai-housing-docs-bench](https://github.com/taza-ae/dubai-housing-docs-bench)

# %%
import glob
import os

import matplotlib.pyplot as plt
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-housing-docs-bench/v1.1.1/"
CREDIT = "Source: Taza (https://taza.ae), dubai-housing-docs-bench"


def path(name, folder):
    """Find a file of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RELEASE + folder + name


docs = pd.read_csv(path("documents.csv", "data/"), dtype=str, keep_default_na=False)
docs.groupby(["split", "layout"]).size().unstack(fill_value=0)

# %% [markdown]
# ## One page in each layout
#
# Layout D is only in the test split. It has its own words for the fields and prints the value above the label.

# %%
fig, axes = plt.subplots(1, 4, figsize=(20, 6))
for ax, layout in zip(axes, "ABCD"):
    row = docs[(docs.layout == layout) & (docs.split == "test") & (docs.doc_type == "utility_bill")].iloc[0]
    ax.imshow(plt.imread(path(row.file_name, "data/test/"), format="jpg"))
    ax.set_title(f"Layout {layout}, {row.language}, {row.condition}")
    ax.axis("off")
fig.text(0.01, 0.01, CREDIT)
plt.show()

# %% [markdown]
# ## The right answers for one contract

# %%
contract = docs[(docs.doc_type == "tenancy_contract") & (docs.split == "test")].iloc[0]
contract[contract != ""].to_frame("value")

# %% [markdown]
# ## Words that do not agree with the figures
#
# On a few receipts and cheques the amount in words was changed on purpose. A careful reader notices.

# %%
docs.loc[docs.words_agree_with_figures == "no", ["id", "split", "amount", "amount_in_words"]].head(8)

# %% [markdown]
# ## What an open vision model and OCR tools reach
#
# The vision model answers from the picture. For the OCR tools one set of rules finds the fields, so what changes is who read the page.

# %%
base = pd.read_csv(path("baselines.csv", "results/")).set_index("system")
ax = base[["seen_layouts_f1", "new_layout_f1"]].iloc[::-1].plot.barh(color=["#1d7c8c", "#d9502a"], figsize=(9, 4), xlim=(0, 1))
ax.legend(["layouts A to C", "layout D, only in the test"])
ax.set_xlabel("Field F1, test split")
ax.set_ylabel("")
plt.figtext(0.01, -0.03, CREDIT)
plt.show()

# %% [markdown]
# Score your own model with `python -m docbench.score` from the GitHub repository. Real rents and prices for every
# area of Dubai: [taza.ae/dubai](https://taza.ae/dubai/).
