import pytest
from common import destination

def test_no_overwrite(tmp_path):
    p=tmp_path/"existing";p.write_text("x")
    with pytest.raises(ValueError):destination(str(p))

def test_seconds():
    from engine import seconds
    assert seconds("1.5")=="1.5"
    with pytest.raises(ValueError):seconds("nan")

def test_probe(tmp_path,monkeypatch):
    import engine
    p=tmp_path/"a.mp4";p.write_bytes(b"test")
    monkeypatch.setattr(engine,"command",lambda args,*a:'{"streams": []}')
    assert engine.run("probe",{"input":str(p)})=={"streams":[]}
