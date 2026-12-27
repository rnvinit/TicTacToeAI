# Reproducibility audit — 2026-12-27

Static review of ai.py, game.py imports and repository inventory; no runtime test.

- Entry point: python game.py. Uses Python standard library and Tkinter; a graphical environment is required.
- AI uses Minimax with alpha-beta bounds and random tie-breaking. Penalty maps modify scores; this is not evidence of a trained ML model.
- For repeatable experiments record random seeds, initial boards, player ordering, difficulty/personality and penalty-map state. Compare win/draw/loss and latency across identical scenarios.
- get_confidence maps a heuristic score to 0–100; it is not a calibrated probability.
- Add automated tests for legal moves, terminal boards, board restoration, forced wins/blocks and deterministic seeded ties before making performance claims.
