"""Sends papers to happentown.arkvital.com through its upload door (server_code/Intake.py)."""
import requests

from . import base
from .base import StepError


BATCH = 8  # findings per upload: Anvil stops a request after 30 seconds


class KeyRefused(StepError):
    pass


def _call(method, path, key, **kw):
    try:
        r = requests.request(method, "%s/_/api/intake/%s" % (base.SITE, path), headers={"X-Intake-Key": key}, timeout=(15, 60), **kw)
    except requests.RequestException as e:
        raise StepError("the website didn't answer (%s)" % type(e).__name__)
    try:
        data = r.json()
    except ValueError:
        data = None
    if r.status_code == 401 and isinstance(data, dict):
        raise KeyRefused(data.get("error") or "The key was refused.")
    if r.status_code != 200 or not isinstance(data, dict) or not data.get("ok"):
        raise StepError((data or {}).get("error") or ("the website answered %d%s" % (
            r.status_code, ": is the new version published in Anvil?" if r.status_code == 404 else "")))
    return data


def ping(key):
    if not key:
        raise KeyRefused("No key yet.")
    return _call("GET", "ping", key)


def send(key, meta, findings):
    paper = {k: meta.get(k, "") for k in ("key", "city", "kind", "title", "title_en", "body", "published", "lang", "pages")}
    paper["source_url"] = meta["url"]
    total = {"findings": 0, "notices": 0}
    for i in range(0, len(findings), BATCH):
        part = findings[i:i + BATCH]
        r = _post(key, paper, part)
        total = {k: total[k] + r[k] for k in total}
    return total


def _post(key, paper, findings):
    # Only the passages behind the findings are republished; the rest stays at the source, one click away.
    paper = dict(paper)
    paper["text"] = "\n\n".join(dict.fromkeys(f["excerpt"] for f in findings))
    return _call("POST", "paper", key, json={"paper": paper, "findings": findings})
