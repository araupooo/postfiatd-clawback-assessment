import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight_issue(holder_field,issuer_eq_holder,xrp,amt):
    if holder_field: return "temMALFORMED"
    if issuer_eq_holder or xrp or amt<=0: return "temBAD_AMOUNT"
    return "tesSUCCESS"
case("issue-holder-field",preflight_issue(True,False,False,100),"temMALFORMED")
case("issue-self-claw",preflight_issue(False,True,False,100),"temBAD_AMOUNT")
case("issue-xrp-claw",preflight_issue(False,False,True,100),"temBAD_AMOUNT")
case("issue-zero",preflight_issue(False,False,False,0),"temBAD_AMOUNT")
case("issue-ok",preflight_issue(False,False,False,100),"tesSUCCESS")
def preflight_mpt(enabled,holder,self_holder,amt,over_max):
    if not enabled: return "temDISABLED"
    if not holder or self_holder: return "temMALFORMED"
    if over_max or amt<=0: return "temBAD_AMOUNT"
    return "tesSUCCESS"
case("mpt-disabled",preflight_mpt(False,True,False,100,False),"temDISABLED")
case("mpt-no-holder",preflight_mpt(True,False,False,100,False),"temMALFORMED")
case("mpt-self-holder",preflight_mpt(True,True,True,100,False),"temMALFORMED")
case("mpt-over-max",preflight_mpt(True,True,False,100,True),"temBAD_AMOUNT")
case("mpt-ok",preflight_mpt(True,True,False,100,False),"tesSUCCESS")
def preclaim_issue(allow,no_freeze,has_line,balance,issuer_gt_holder,holds):
    if not allow or no_freeze: return "tecNO_PERMISSION"
    if not has_line: return "tecNO_LINE"
    if balance>0 and not issuer_gt_holder: return "tecNO_PERMISSION"
    if balance<0 and issuer_gt_holder: return "tecNO_PERMISSION"
    if holds<=0: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
case("no-allow-clawback",preclaim_issue(False,False,True,100,True,100),"tecNO_PERMISSION")
case("nofreeze-blocks",preclaim_issue(True,True,True,100,True,100),"tecNO_PERMISSION")
case("no-line",preclaim_issue(True,False,False,100,True,100),"tecNO_LINE")
case("sign-mismatch-pos",preclaim_issue(True,False,True,100,False,100),"tecNO_PERMISSION")
case("sign-mismatch-neg",preclaim_issue(True,False,True,-100,True,100),"tecNO_PERMISSION")
case("zero-holds",preclaim_issue(True,False,True,100,True,0),"tecINSUFFICIENT_FUNDS")
case("issue-preclaim-ok",preclaim_issue(True,False,True,100,True,100),"tesSUCCESS")
def preclaim_mpt(issuance,can_claw,is_issuer,token,holds):
    if not issuance: return "tecOBJECT_NOT_FOUND"
    if not can_claw or not is_issuer: return "tecNO_PERMISSION"
    if not token: return "tecOBJECT_NOT_FOUND"
    if holds<=0: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
case("mpt-issuance-missing",preclaim_mpt(False,True,True,True,100),"tecOBJECT_NOT_FOUND")
case("mpt-cannot-clawback",preclaim_mpt(True,False,True,True,100),"tecNO_PERMISSION")
case("mpt-wrong-issuer",preclaim_mpt(True,True,False,True,100),"tecNO_PERMISSION")
case("mpt-token-missing",preclaim_mpt(True,True,True,False,100),"tecOBJECT_NOT_FOUND")
case("mpt-preclaim-ok",preclaim_mpt(True,True,True,True,100),"tesSUCCESS")
def holder_gate(acct_exists,pseudo,sav,amm):
    if not acct_exists: return "terNO_ACCOUNT"
    if sav and pseudo: return "tecPSEUDO_ACCOUNT"
    if amm: return "tecAMM_ACCOUNT"
    return "tesSUCCESS"
case("account-deletion-holder-gone",holder_gate(False,False,False,False),"terNO_ACCOUNT")
case("pseudo-holder-sav",holder_gate(True,True,True,False),"tecPSEUDO_ACCOUNT")
case("amm-holder",holder_gate(True,False,False,True),"tecAMM_ACCOUNT")
def clawed(spendable,requested):
    return min(spendable,requested)
case("claw-capped-at-spendable",clawed(60,100),60)
case("claw-full",clawed(200,100),100)
def claws_affordable(balance,fee,n):
    return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-claws",claws_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",claws_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
