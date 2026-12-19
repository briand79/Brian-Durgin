import json
import sys
def main():
    data = json.load(open(sys.argv[1]))
    target = float(sys.argv[2])
    values = [float(v["max_freq"]) for v in data.get("fmax", {}).values() if isinstance(v, dict) and "max_freq" in v]
    minimum = min(values) if values else 0.0
    violations = int(data.get("timing_violations", 0) or 0)
    sys.stdout.write("target " + str(target) + " MHz min fmax " + str(minimum) + " violations " + str(violations) + "\n")
    return 1 if minimum < target or violations else 0
if __name__ == "__main__":
    raise SystemExit(main())
