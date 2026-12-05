from pathlib import Path
import subprocess, shutil, json, os, re


def command(args, timeout=60, binary=False):
    if not shutil.which(args[0]):
        raise ValueError(f"Install {args[0]} and add it to PATH.")
    p=subprocess.run(args, capture_output=True, timeout=timeout, shell=False)
    if p.returncode:
        raise ValueError(p.stderr.decode("utf-8", "replace")[-4000:] or f"Exit code {p.returncode}")
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def source(value):
    p=Path(value).expanduser().resolve(strict=True)
    if not p.is_file(): raise ValueError("Select an existing file")
    return p


def destination(value):
    if not value.strip(): raise ValueError("Enter an output path")
    p=Path(value).expanduser().resolve()
    if p.exists(): raise ValueError("Output exists; choose a new path")
    if not p.parent.is_dir(): raise ValueError("Output folder does not exist")
    return p


def digest(path, algorithm="sha256"):
    import hashlib
    h=hashlib.new(algorithm)
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()
