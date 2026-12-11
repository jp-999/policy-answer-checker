# Policy Answer Checker

Check a customer support answer against a policy and see the policy wording behind each supported claim. Requires Python 3.10 or newer. It runs locally with the standard library.

[Try the browser demo](https://jp-999.github.io/policy-answer-checker/) with the included examples or paste your own policy and answer.

## Run it

```sh
python3 checker.py examples/policy.txt examples/mixed.txt
```

The command prints a JSON array in answer order. Each entry has the claim, its status, and the matching policy statement as evidence when available. An `unsupported` status means the checker found no matching statement. The claim might be absent from the policy, contradicted by it, or phrased differently.

You can also call `check(reference, answer)` from Python with two strings. An empty answer returns an empty list.

## Examples and tests

All three examples use the same fictional store policy.

| Answer file | Expected result |
| --- | --- |
| `supported.txt` | Supports the 30-day window for unopened items. |
| `unsupported.txt` | Flags the changed condition permitting opened items. |
| `mixed.txt` | Supports the refund method and flags the promise of free return shipping. |

```sh
python3 -m unittest -v
```

The tests run all three examples through the CLI and exercise the Python function with changed eligibility conditions and dollar amounts.

## How it works

The checker uses sentences and plain-text list items as claim units. It compares whole units after collapsing whitespace and removing a final period. It keeps case, numbers, and the rest of the punctuation. Whole-unit matching lets it flag an answer that drops a condition within the same policy sentence.

Paraphrases such as “We refund your original payment method” get flagged even if the policy says “Refunds go back to the original payment method.” Multiple facts in one sentence receive one verdict. The splitter keeps dotted abbreviations like “U.S.” inside a statement, so it can group two sentences when an abbreviation ends the first one. A condition stated in a separate heading or sentence may be missed even if the quoted sentence matches exactly.

The first thing I'd change is to carry section headings and nearby eligibility conditions into the evidence check. I'd test that with a policy that lists a benefit under a heading limiting who qualifies.
