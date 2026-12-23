from main import run
import simulator

ref = run(simulator.frames(), out="output")
winners = [e["winner"] for e in ref.events if e["winner"]]
assert winners == ["B", "B", "A", "A"], winners
assert [e["call"] for e in ref.events if e["call"] == "FAULT"] == ["FAULT"]
print("ALL TESTS PASSED")
