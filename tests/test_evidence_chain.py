from agent_platform.evidence_chain import EvidenceChain


def test_record_and_retrieve():
    chain = EvidenceChain(task_id="t1")
    chain.record("agent", "orchestrator", {"input": "x"}, {"output": "y"}, "reason")
    assert len(chain) == 1
    assert chain.last().actor_name == "orchestrator"


def test_immutability_of_get():
    chain = EvidenceChain(task_id="t2")
    chain.record("system", "init", {}, {})
    retrieved = chain.get_chain()
    retrieved.pop()
    assert len(chain) == 1
