"""Isolated K6 replay using verified K5C runtime dependencies."""
import os, sys, shutil
os.environ["KM_K5C_PATCHED"] = "1"
from k5c_runtime import k, C

D = C / "patched"
K = C.parent / "phase-k6"
k.LAB = K
k.prefix = "km6"


def main():
    if not __debug__ or shutil.disk_usage("C:/").free < 10 * 2**30 or shutil.disk_usage(K).free < 10 * 2**30:
        raise RuntimeError("Check storage and assertions before rehearsal")
    mode = sys.argv[1]
    if mode == "prepare":
        for name in ["api-image", "web-image", "database-image", "bases", "plan"]:
            source = D / (name + ".json")
            with (K / source.name).open("xb") as out:
                out.write(source.read_bytes())
    elif mode == "storage":
        from k5c_storage import collect
        collect()
    elif mode == "bench":
        from k5c_bench import sample
        from k5b_tunnel import tunnel
        k.init()
        k.identity()
        assert k.data["default_gateway"]
        with tunnel(k.CLI, k.ENV, k.container("api")), k.session() as client:
            sample(client, k.read(k.work / "owner.private"), "k6")
    else:
        k.main()


if __name__ == "__main__":
    main()

