from review_flow import run


def test_resume():
    for decision in (False,True):
        log = run("Ankara",lambda preview:decision)
        names = [e["step"] for e in log]
        assert names.count("sql")==1
        assert names.index("pause")<names.index("approval")
        assert ("report" in names)==decision
        assert log[-1]["elapsed_ms"]>=0
