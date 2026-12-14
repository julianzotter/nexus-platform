# Numeric boundary QA — engineering reference stack v1.3.0

Status: REVIEW_REQUIRED. Synthetic reference only; not a design check, production release, or independent review.

Fresh local master replay: 5/5 original unit tests and 3/3 ASGI smoke tests pass. Additional stress cases on the simply supported Euler-Bernoulli reference expose open numerical-domain issues. Base fixture: L=6000 mm, q=10 N/mm, E=200000 MPa, I=100000000 mm4.

| Case | Input delta | Observation | Required action |
|---|---|---|---|
| Q01 | E=1e308, I=1e5 | Returned w=0.0 although exact positive result is approximately 1.6875e-299 mm | Reject unsupported intermediates or implement scaled arithmetic |
| Q02 | L=10**400 | Direct Python call raises OverflowError; REST returns 422 | Normalize out-of-domain direct calls to typed errors |
| Q03 | L=1e-100, q=1e-250 | Nonzero inputs yield all zero outputs by underflow | Define supported numeric domain and reject unrepresentable results |
| Q04 | L=6000 versus 6000.0 | Equal physical result, unequal input SHA-256 | Document representation identity versus normalized semantic identity |

Reproduce against the extracted reference kernel with `assets.kernel.beam_udl`. Do not treat extreme synthetic values as realistic engineering inputs. Add boundary regressions, explicit unit/domain validation, and independent review before promotion. No source corpus, project data, or private references included. No kernel changes in this commit.
