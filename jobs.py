"""Run tasks in the background so web requests return immediately.

Jobs live in memory and disappear when the app restarts.
"""
import logging
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

log = logging.getLogger("spm.jobs")
_pool = ThreadPoolExecutor(max_workers=4)
_jobs: dict[str, dict] = {}
_lock = threading.Lock()
_MAX_JOBS = 300


def friendly_error(e: Exception) -> str:
    """Return a clean user-facing message for an exception."""
    return str(e) or type(e).__name__


def submit(fn, *args, **kwargs) -> str:
    """Start fn(progress, *args, **kwargs) in the background. Returns a job ID."""
    job_id = uuid.uuid4().hex
    job = {"status": "running", "stage": "Starting", "result": None, "error": None, "started": time.time()}
    with _lock:
        if len(_jobs) >= _MAX_JOBS:
            finished = [k for k, j in _jobs.items() if j["status"] != "running"]
            for k in finished[: len(_jobs) - _MAX_JOBS + 1]:
                _jobs.pop(k, None)
        _jobs[job_id] = job

    def progress(stage: str):
        job["stage"] = stage

    def run():
        try:
            job["result"] = fn(progress, *args, **kwargs)
            job["status"] = "done"
        except Exception as e:  # noqa: BLE001
            log.exception("Job %s (%s) failed", job_id, getattr(fn, "__name__", fn))
            job["error"] = friendly_error(e)
            job["status"] = "error"

    _pool.submit(run)
    return job_id


def get(job_id: str) -> dict | None:
    job = _jobs.get(job_id)
    if job is None:
        return None
    out = {k: job[k] for k in ("status", "stage", "result", "error")}
    out["elapsed"] = round(time.time() - job["started"])
    return out
