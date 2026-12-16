# Postfiatd Clawback Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/Clawback.cpp` L35-L52 Issue preflight: Holder field present `temMALFORMED`; issuer==holder, XRP, or non-positive `temBAD_AMOUNT` (holder encoded in Amount issuer field).
- Clawback.cpp L54-L76 MPT preflight: featureMPTokensV1 off `temDISABLED`; missing Holder or issuer==holder `temMALFORMED`; over maxMPTokenAmount/non-positive `temBAD_AMOUNT`.
- Clawback.cpp L105-L156 Issue preclaim: AllowTrustLineClawback unset or NoFreeze set `tecNO_PERMISSION` L116-L121; no trustline `tecNO_LINE` L123-L126; balance-sign/address-order mismatch `tecNO_PERMISSION` L128-L136; holder holds <= 0 (accountHolds, freeze ignored) `tecINSUFFICIENT_FUNDS` L145-L154.
- Clawback.cpp L158-L192 MPT preclaim: issuance missing `tecOBJECT_NOT_FOUND`; lsfMPTCanClawback unset or wrong issuer `tecNO_PERMISSION`; holder token missing `tecOBJECT_NOT_FOUND`; holds <= 0 `tecINSUFFICIENT_FUNDS`.
- Clawback.cpp L194-L220 preclaim: issuer/holder account missing `terNO_ACCOUNT`; pseudo-account holder under featureSingleAssetVault `tecPSEUDO_ACCOUNT`; AMM holder `tecAMM_ACCOUNT`.
- Clawback.cpp L222-L292 doApply: claw amount capped at spendable accountHolds (freeze ignored) via rippleCredit min(spendable, requested) for both Issue and MPT.

## Findings
- F1 (medium): clawback ignores freeze (fhIGNORE_FREEZE) — frozen holders can still be clawed; freeze is not protection against issuer clawback.
- F2 (low): over-asking silently claws only spendable balance (min cap) rather than failing — modelled claw-capped-at-spendable.
- F3 (low): NoFreeze permanently disables trustline clawback (tecNO_PERMISSION) — issuers must choose at setup.
- F4 (low): AMM/pseudo-account holders are protected from direct clawback (tecAMM_ACCOUNT/tecPSEUDO_ACCOUNT); AMM clawback is a separate path.
- F5 (info): MPT clawback requires lsfMPTCanClawback set at issuance.

## Claim-to-evidence index
- Issue preflight: [source-derived] Clawback.cpp#L35-L52; cases issue-holder-field, issue-self-claw, issue-xrp-claw, issue-zero, issue-ok.
- MPT preflight: [source-derived] Clawback.cpp#L54-L76; cases mpt-disabled, mpt-no-holder, mpt-self-holder, mpt-over-max, mpt-ok.
- Issue preclaim: [source-derived] Clawback.cpp#L105-L156; cases no-allow-clawback, nofreeze-blocks, no-line, sign-mismatch-pos, sign-mismatch-neg, zero-holds, issue-preclaim-ok.
- MPT preclaim: [source-derived] Clawback.cpp#L158-L192; cases mpt-issuance-missing, mpt-cannot-clawback, mpt-wrong-issuer, mpt-token-missing, mpt-preclaim-ok.
- Holder gates: [source-derived] Clawback.cpp#L194-L220; cases pseudo-holder-sav, amm-holder.
- Apply cap: [modelled] Clawback.cpp#L222-L292; cases claw-capped-at-spendable, claw-full.
- Account deletion interaction: [source-derived] deleted holder/issuer `terNO_ACCOUNT`; case account-deletion-holder-gone. [unsupported] live deleted-holder state.
- Resource exhaustion: [modelled] fee-bounded claw count; cases resource-exhaustion-1000-claws, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/clawback.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
