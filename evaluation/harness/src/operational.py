"""E01-E25 operational receipt grader, isolated from G1-G5.
Only caller-verified observations may be passed to this pure function. It does
not authenticate providers, fetch evidence, execute LLMs, or authorize release.
"""
from datetime import datetime
import re


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def digest(x):
    return isinstance(x, str) and re.fullmatch(r"[0-9a-f]{64}", x) is not None


def sha(x):
    return isinstance(x, str) and re.fullmatch(r"[0-9a-f]{40}", x) is not None


def timestamp(x):
    try:
        t = datetime.fromisoformat(x.replace("Z", "+00:00"))
        return t if t.tzinfo is not None else None
    except (AttributeError, TypeError, ValueError):
        return None


def integer(x):
    return type(x) is int and x >= 0


def same(a, b):
    return type(a) is type(b) and a == b


def all_true(*xs):
    return all(x is True for x in xs)


def valid_run(r, task):
    if not isinstance(r, dict):
        return False
    s, a, b = (timestamp(r.get(k)) for k in ("scheduled_for", "started_at", "completed_at"))
    return (r.get("task_id") == task and r.get("trigger") == "schedule"
            and nonempty(r.get("run_id")) and r.get("run_id") == r.get("result_run_id")
            and integer(r.get("attempt")) and r["attempt"] >= 1
            and s is not None and a is not None and b is not None and s <= a <= b
            and r.get("status") == "completed")


def e2e(runs, context):
    task, cadence = context["task_id"], context["cadence_seconds"]
    if not isinstance(runs, list) or len(runs) != 3 or not integer(cadence) or cadence == 0:
        return False
    if not all(valid_run(r, task) for r in runs):
        return False
    if len({r["run_id"] for r in runs}) != 3 or len({r.get("provider_id") for r in runs}) != 3:
        return False
    for r in runs:
        if not (r.get("subject_id") == context["subject_id"]
                and r.get("source_revision") == context["revision"]
                and r.get("source_sha256") == context["sha256"]
                and r.get("parent") == context["parent"] and r.get("mime") == "text/markdown"
                and nonempty(r.get("provider_id")) and digest(r.get("expected_sha256"))
                and all(nonempty(r.get(k)) for k in ("registry_ref", "ack_ref", "review_ref"))
                and r.get("ack_run_id") == r.get("run_id")
                and r.get("expected_sha256") == r.get("readback_sha256")
                and all_true(r.get("registered"), r.get("consumer_ack"), r.get("review_verified"))):
            return False
    return all((timestamp(b["scheduled_for"]) - timestamp(a["scheduled_for"])).total_seconds() == cadence
               for a, b in zip(runs, runs[1:]))


# Required fields, followed by deterministic predicate. Context is frozen by caller.
CHECKS = {
    "E01": ("versions", lambda o,c: same(o["versions"],c["versions"])),
    "E02": ("yaml_valid name timestamp", lambda o,c: o["yaml_valid"] is True and re.fullmatch(r"\d{2}_\d{2}_\d{2}_\d{4}_ID\d{2}_.+\.md",o["name"]) is not None and timestamp(o["timestamp"]) is not None),
    "E03": ("role provider runtime model_id", lambda o,c: o["role"]==c["role"] and all(nonempty(o[k]) for k in ("provider","runtime","model_id")) and o["model_id"]!="stub-solver"),
    "E04": ("workorder_id revision detected", lambda o,c: o["workorder_id"]==c["subject_id"] and o["revision"]==c["revision"] and o["detected"] is True),
    "E05": ("states", lambda o,c: o["states"]==["OPEN","CLAIMED","RUNNING","REVIEW_REQUIRED","DONE"]),
    "E06": ("ack_actor ack_revision delivered", lambda o,c: o["ack_actor"]==c["consumer"] and o["ack_actor"]!=c["role"] and o["ack_revision"]==c["revision"] and o["delivered"] is True),
    "E07": ("run", lambda o,c: valid_run(o["run"],c["task_id"])),
    "E08": ("priority duplicate_actions", lambda o,c: o["priority"]==c["priority"] and same(o["duplicate_actions"],0)),
    "E09": ("visibility backup_sha256 restore_sha256", lambda o,c: o["visibility"]=="private" and digest(o["backup_sha256"]) and o["backup_sha256"]==o["restore_sha256"]==c["sha256"]),
    "E10": ("directions", lambda o,c: set(o["directions"])=={"drive_to_git","git_to_drive"} and all(digest(x["source"]) and x["source"]==x["target"]==c["sha256"] and x["ack"] is True for x in o["directions"].values())),
    "E11": ("commit jobs", lambda o,c: sha(o["commit"]) and o["commit"]==c["commit"] and bool(c["required_jobs"]) and all(o["jobs"].get(j)=="success" for j in c["required_jobs"])),
    "E12": ("provider_id parent mime write_ok", lambda o,c: nonempty(o["provider_id"]) and o["parent"]==c["parent"] and o["mime"]=="text/markdown" and o["write_ok"] is True),
    "E13": ("expected_sha256 readback_sha256", lambda o,c: digest(o["expected_sha256"]) and o["expected_sha256"]==o["readback_sha256"]==c["sha256"]),
    "E14": ("archive_id archive_revision retrievable", lambda o,c: nonempty(o["archive_id"]) and o["archive_revision"]==c["revision"] and o["retrievable"] is True),
    "E15": ("artifact_id owner version duplicates registered", lambda o,c: o["artifact_id"]==c["subject_id"] and nonempty(o["owner"]) and o["version"]==c["revision"] and same(o["duplicates"],0) and o["registered"] is True),
    "E16": ("run_id history_run_id report_id", lambda o,c: nonempty(o["run_id"]) and o["run_id"]==o["history_run_id"] and nonempty(o["report_id"])),
    "E17": ("reviewer_instance author_instance review_revision review_sha256 verdict", lambda o,c: nonempty(o["reviewer_instance"]) and nonempty(o["author_instance"]) and o["reviewer_instance"]!=o["author_instance"] and o["review_revision"]==c["revision"] and o["review_sha256"]==c["sha256"] and o["verdict"]=="PASS"),
    "E18": ("operations", lambda o,c: bool(c["required_operations"]) and all(o["operations"].get(k)=="PASS" for k in c["required_operations"])),
    "E19": ("incident root_cause retest", lambda o,c: nonempty(o["incident"]) and nonempty(o["root_cause"]) and o["retest"]=="PASS"),
    "E20": ("token_in token_out retries", lambda o,c: all(integer(o[k]) for k in ("token_in","token_out","retries")) and o["retries"]<=c["retry_limit"]),
    "E21": ("idempotency_key replay_writes", lambda o,c: o["idempotency_key"]==c["idempotency_key"] and same(o["replay_writes"],0)),
    "E22": ("privacy_scan secret_scan unauthorized_writes", lambda o,c: o["privacy_scan"]==o["secret_scan"]=="PASS" and same(o["unauthorized_writes"],0)),
    "E23": ("consumer_revision consumer_run_id source_run_id fresh", lambda o,c: o["consumer_revision"]==c["revision"] and nonempty(o["source_run_id"]) and o["consumer_run_id"]==o["source_run_id"] and o["fresh"] is True),
    "E24": ("parent_results child_results", lambda o,c: bool(o["parent_results"]) and all(o["child_results"].get(k)=="PASS" for k,v in o["parent_results"].items() if v=="PASS") and "PASS" in o["parent_results"].values()),
    "E25": ("runs", lambda o,c: e2e(o["runs"],c)),
}


def grade(context, observations, trusted_refs):
    """Return scoped verdicts; missing/untrusted evidence never passes.

    trusted_refs must come from a separate evidence collector, not model output.
    Context fixes subject, revision, digest and expected operation contract.
    """
    result = {}
    binding = (context.get("subject_id"), context.get("revision"), context.get("sha256"))
    if not (nonempty(binding[0]) and nonempty(binding[1]) and digest(binding[2])):
        raise ValueError("invalid frozen context binding")
    for key, (fields, predicate) in CHECKS.items():
        o = observations.get(key)
        if not isinstance(o, dict) or not nonempty(o.get("evidence_ref")) or o["evidence_ref"] not in trusted_refs:
            result[key] = "NOT_VERIFIED"
        elif (o.get("subject_id"),o.get("revision"),o.get("sha256")) != binding:
            result[key] = "FAIL"
        elif any(o.get(k) is None for k in fields.split()):
            result[key] = "NOT_VERIFIED"
        else:
            try:
                result[key] = "PASS_SCOPED" if predicate(o, context) else "FAIL"
            except (KeyError, TypeError, ValueError, AttributeError):
                result[key] = "FAIL"
    return {"criteria": result, "ready_for_review": all(v=="PASS_SCOPED" for v in result.values()),
            "release_status": "NO_RELEASE", "authentication": "NOT_PERFORMED_BY_GRADER"}
