import json
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def order(links, chosen, goals):
    adj = {}
    for a, b in links:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    script = (
        "const f=require(process.argv[1]),i=JSON.parse(process.argv[2]);"
        "const goals=new Set(i.goals);"
        "console.log(JSON.stringify(f(0,new Set(i.chosen),n=>i.adj[n]||[],n=>goals.has(n))))"
    )
    data = json.dumps({"adj": adj, "chosen": chosen, "goals": goals})
    out = subprocess.run(
        ["node", "-e", script, str(ROOT / "build-path.js"), data],
        capture_output=True, text=True, check=True,
    )
    return [(s["node"], s["goal"]) for s in json.loads(out.stdout)]


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class BuildPathTests(unittest.TestCase):
    # 0 is the class start; goal 3 is three steps away, goal 5 is two.
    LINKS = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (3, 6)]

    def test_walks_to_the_nearest_goal_first(self):
        self.assertEqual(
            order(self.LINKS, [3, 2, 1, 5, 4], [3, 5]),
            [(4, 5), (5, 5), (1, 3), (2, 3), (3, 3)],
        )

    def test_nodes_behind_the_last_goal_come_at_the_end(self):
        self.assertEqual(
            order(self.LINKS, [1, 2, 3, 6], [3]),
            [(1, 3), (2, 3), (3, 3), (6, None)],
        )

    def test_unconnected_nodes_are_left_out(self):
        self.assertEqual(order(self.LINKS, [5], [5]), [])


if __name__ == "__main__":
    unittest.main()
