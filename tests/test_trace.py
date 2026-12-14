"""The judge-facing mission trace: only saved records, only the CFO's own rockets. $0."""
import json

from agents.trace import build


def test_trace_links_the_decision_to_server_proof(tmp_path):
    assert "No live steps yet" in build(tmp_path) and "No rockets ordered" in build(tmp_path)
    call = {"type": "tool_use", "id": "f1", "name": "fly", "input": {"mission": "supply", "why": "avionics | run low"}}
    recs = [{"at": 0, "messages": [{"role": "assistant", "content": [call]}], "cost_usd": 0.5},
            {"at": 1, "messages": [{"role": "user", "content": [{"type": "tool_result", "tool_use_id": "f1", "content": "Flight 50 (rocket heavy-50) has started"}]}]},
            {"at": 2, "messages": [{"role": "user", "content": "Tick 9\nFlight 50 (supply) finished. End of its log:\nok"}]},
            {"at": 3, "messages": [{"role": "assistant", "content": [{"type": "text", "text": "Delivered."}]}]}]
    (tmp_path / "journal-live.jsonl").write_text("\n".join(map(json.dumps, recs)) + '\n{"cut')
    flows = [{"label": x, "state": "LAUNCHED", "tick": 7, "proof": "Orbit achieved", "packet": "flight_playback", "epoch": 9, "seq": 5} for x in ("heavy-50", "heavy-49")]
    (tmp_path / "workflows.jsonl").write_text("\n".join(map(json.dumps, flows)))
    page = build(tmp_path)
    for part in ("1 order(s)", "avionics \\| run low", "Flight 50 (supply) finished.", "| 7 | heavy-50 | LAUNCHED | Orbit achieved | flight_playback 9:5 |", "Delivered."):
        assert part in page
    assert "heavy-49" not in page
