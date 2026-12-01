from pathlib import Path
import hashlib
import time
import sys

try:
    import yara
    YARA_AVAILABLE = True
except Exception:
    yara = None
    YARA_AVAILABLE = False

if getattr(sys, "frozen", False):
    RULES_DIR = Path(sys._MEIPASS) / "pink_cyber" / "rules"
else:
    RULES_DIR = Path(__file__).parent / "rules"

DOUBLE_EXTENSIONS = {".pdf.exe", ".jpg.exe", ".png.exe", ".doc.exe", ".txt.exe", ".mp4.exe"}

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def load_rules():
    if not YARA_AVAILABLE:
        return None
    rule_files = list(RULES_DIR.glob("*.yar")) + list(RULES_DIR.glob("*.yara"))
    if not rule_files:
        return None
    return yara.compile(filepaths={f"rule_{i}": str(p) for i, p in enumerate(rule_files)})

def analyze_file(path: Path, compiled_rules=None):
    started = time.time()
    record = {"path": str(path.resolve()), "size_bytes": None, "sha256": None,
              "alerts": [], "yara_matches": [], "status": "analyzed"}
    try:
        if not path.is_file():
            record["status"] = "skipped_not_file"
            return record
        record["size_bytes"] = path.stat().st_size
        record["sha256"] = sha256_file(path)
        name = path.name.lower()
        if any(name.endswith(s) for s in DOUBLE_EXTENSIONS):
            record["alerts"].append({"severity": "medium", "type": "double_extension",
                "message": "Extensão dupla suspeita; isso, sozinho, não prova malware."})
        if path.suffix.lower() in {".exe", ".dll", ".scr", ".com", ".ps1", ".bat", ".cmd", ".vbs", ".js"}:
            record["alerts"].append({"severity": "info", "type": "executable_or_script",
                "message": "Executável ou script: verifique origem, assinatura digital e contexto."})
        if compiled_rules:
            try:
                matches = compiled_rules.match(str(path), timeout=8)
                record["yara_matches"] = [m.rule for m in matches]
                for match in matches:
                    record["alerts"].append({"severity": "high", "type": "yara_match",
                        "message": f"Correspondência com regra YARA: {match.rule}"})
            except Exception as exc:
                record["alerts"].append({"severity": "low", "type": "yara_error",
                    "message": f"Falha YARA: {type(exc).__name__}"})
    except (PermissionError, OSError) as exc:
        record["status"] = "inaccessible"
        record["error"] = type(exc).__name__
    finally:
        record["analysis_seconds"] = round(time.time() - started, 4)
    return record

def scan_path(target: Path, progress=None):
    target = target.expanduser()
    compiled = load_rules()
    if target.is_file():
        candidates = [target]
    elif target.is_dir():
        candidates = [p for p in target.rglob("*") if p.is_file()]
    else:
        raise FileNotFoundError(f"Caminho não encontrado: {target}")
    records = []
    total = len(candidates)
    for index, path in enumerate(candidates, 1):
        records.append(analyze_file(path, compiled))
        if progress:
            progress(index, total, path)
    return {
        "product": "Pink Cyber", "engine_version": "1.1.0",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "engine": {"yara_available": YARA_AVAILABLE, "yara_rules_loaded": bool(compiled),
                   "automatic_remediation": False},
        "summary": {"files_scanned": len(records),
                    "alerts": sum(bool(r["alerts"]) for r in records),
                    "inaccessible": sum(r["status"] == "inaccessible" for r in records)},
        "results": records
    }
