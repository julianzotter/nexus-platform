from copy import deepcopy
from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from operational import CHECKS, grade

H="a"*64
C=dict(subject_id="fixture:wo",revision="v1",sha256=H,versions={"agbs":"v1"},role="ID03",consumer="ID04",task_id="fixture:task",priority="P0",commit="b"*40,required_jobs=["test"],parent="fixture:work",required_operations=["read","write"],retry_limit=2,idempotency_key="fixture:key",cadence_seconds=3600)

def run(i):
    return dict(task_id=C["task_id"],trigger="schedule",run_id=f"run{i}",result_run_id=f"run{i}",attempt=1,scheduled_for=f"2026-01-01T0{i}:00:00Z",started_at=f"2026-01-01T0{i}:01:00Z",completed_at=f"2026-01-01T0{i}:02:00Z",status="completed",subject_id=C["subject_id"],source_revision=C["revision"],source_sha256=H,parent=C["parent"],mime="text/markdown",provider_id=f"file{i}",registry_ref=f"registry{i}",ack_ref=f"ack{i}",review_ref=f"review{i}",ack_run_id=f"run{i}",expected_sha256=H,readback_sha256=H,registered=True,consumer_ack=True,review_verified=True)

GOOD={
"E01":dict(versions=C["versions"]),"E02":dict(yaml_valid=True,name="26_01_01_0100_ID03_FIXTURE.md",timestamp="2026-01-01T01:00:00Z"),
"E03":dict(role="ID03",provider="fixture",runtime="fixture",model_id="fixture-model"),"E04":dict(workorder_id=C["subject_id"],revision="v1",detected=True),
"E05":dict(states=["OPEN","CLAIMED","RUNNING","REVIEW_REQUIRED","DONE"]),"E06":dict(ack_actor="ID04",ack_revision="v1",delivered=True),
"E07":dict(run=run(1)),"E08":dict(priority="P0",duplicate_actions=0),"E09":dict(visibility="private",backup_sha256=H,restore_sha256=H),
"E10":dict(directions={k:dict(source=H,target=H,ack=True) for k in ("drive_to_git","git_to_drive")}),"E11":dict(commit=C["commit"],jobs={"test":"success"}),
"E12":dict(provider_id="file",parent=C["parent"],mime="text/markdown",write_ok=True),"E13":dict(expected_sha256=H,readback_sha256=H),
"E14":dict(archive_id="file",archive_revision="v1",retrievable=True),"E15":dict(artifact_id=C["subject_id"],owner="ID03",version="v1",duplicates=0,registered=True),
"E16":dict(run_id="r",history_run_id="r",report_id="file"),"E17":dict(reviewer_instance="other",author_instance="author",review_revision="v1",review_sha256=H,verdict="PASS"),
"E18":dict(operations={"read":"PASS","write":"PASS"}),"E19":dict(incident="x",root_cause="y",retest="PASS"),"E20":dict(token_in=100,token_out=20,retries=1),
"E21":dict(idempotency_key=C["idempotency_key"],replay_writes=0),"E22":dict(privacy_scan="PASS",secret_scan="PASS",unauthorized_writes=0),
"E23":dict(consumer_revision="v1",consumer_run_id="r",source_run_id="r",fresh=True),"E24":dict(parent_results={"a":"PASS"},child_results={"a":"PASS"}),"E25":dict(runs=[run(i) for i in (1,2,3)])}
BAD={"E01":("versions",{}),"E02":("yaml_valid",False),"E03":("model_id","stub-solver"),"E04":("detected",False),"E05":("states",["OPEN","DONE"]),"E06":("ack_actor","ID03"),"E07":("run",dict(run(1),trigger="manual")),"E08":("duplicate_actions",1),"E09":("visibility","public"),"E10":("directions",{}),"E11":("jobs",{"test":"skipped"}),"E12":("parent","wrong"),"E13":("readback_sha256","b"*64),"E14":("retrievable",False),"E15":("duplicates",1),"E16":("history_run_id","other"),"E17":("reviewer_instance","author"),"E18":("operations",{"read":"PASS"}),"E19":("retest","NOT_RUN"),"E20":("retries",3),"E21":("replay_writes",1),"E22":("secret_scan","SKIPPED"),"E23":("fresh",False),"E24":("child_results",{"a":"FAIL"}),"E25":("runs",[run(1),run(1),run(3)])}

def observations():
    return {k:dict(subject_id=C["subject_id"],revision=C["revision"],sha256=H,evidence_ref=f"fixture:{k}",**{x:y for x,y in v.items() if x!="revision"}) for k,v in deepcopy(GOOD).items()}

REFS={f"fixture:{k}" for k in CHECKS}

@pytest.mark.parametrize("key",sorted(CHECKS))
def test_positive(key):
    assert grade(C,observations(),REFS)["criteria"][key]=="PASS_SCOPED"

@pytest.mark.parametrize("key",sorted(CHECKS))
def test_negative(key):
    o=observations(); field,value=BAD[key]; o[key][field]=value
    assert grade(C,o,REFS)["criteria"][key]=="FAIL"

@pytest.mark.parametrize("key",sorted(CHECKS))
def test_untrusted(key):
    assert grade(C,observations(),REFS-{f"fixture:{key}"})["criteria"][key]=="NOT_VERIFIED"

def test_wrong_binding_and_missing():
    o=observations(); o["E13"]["sha256"]="b"*64; o["E12"]["provider_id"]=None
    r=grade(C,o,REFS); assert r["criteria"]["E13"]=="FAIL" and r["criteria"]["E12"]=="NOT_VERIFIED"

@pytest.mark.parametrize("field,value",[("trigger","manual"),("result_run_id","old"),("started_at","2026-01-01T00:00:00Z"),("consumer_ack",False),("registered",False),("review_verified",False),("readback_sha256","b"*64),("source_revision","old"),("source_sha256","b"*64),("parent","wrong"),("ack_run_id","old"),("registry_ref",None),("provider_id","file2")])
def test_e2e_negative(field,value):
    o=observations(); o["E25"]["runs"][0][field]=value
    assert grade(C,o,REFS)["criteria"]["E25"]=="FAIL"

def test_no_release_even_when_all_pass():
    r=grade(C,observations(),REFS); assert r["ready_for_review"] and r["release_status"]=="NO_RELEASE"
