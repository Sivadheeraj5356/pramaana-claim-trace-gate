# Arithmetic claim-trace gate

A small, original proof-of-work prototype inspired by the evaluation-harness part of Pramaana Labs' Research Intern role. Not affiliated with Pramaana. This is not a Lean prover, a model, or a company integration.

## Run

Python 3, standard library only.

```sh
python claim_gate.py --self-test
python claim_gate.py
python claim_gate.py evidence.json
```

The built-in example multiplies unit price by quantity, then subtracts a discount. CLI exit codes: 0 verified, 1 wrong arithmetic, 2 invalid input.

## Contract

Input JSON has `facts`, a map of named integer values, and `steps`, an array with `id`, `op`, `args`, and `expected`. Operations are `add`, `sub`, and `mul`. Each argument names a fact or an already verified step. Each accepted step emits its references and result.

Rejects duplicate IDs, unsupported operations, missing/forward references, booleans posing as integers, strings posing as numbers, and empty step lists. A wrong intermediate result stops the trace. No eval or network access.

## Verification

12 unit tests cover correct chains, addition, wrong intermediates, duplicate IDs, missing/forward references, type errors, unsupported operations, empty proofs and trace provenance. Tests passed locally, then the committed file was fetched back, exact-matched and tested again.

## Limits

All inputs are synthetic. Facts are assumed, not independently verified. The verifier proves only exact integer arithmetic within this tiny language. It cannot prove that a policy is correct, a medical claim is safe, or a model's natural-language reasoning is valid. No private data, patient records or proprietary code are included.
