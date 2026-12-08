"""Run individual Phase II packages or the complete vendor-engine evaluation."""
import argparse
import importlib
import traceback

from common import *


PACKAGES = {13:"images",14:"design",15:"optimize",16:"analysis",
            17:"creation",18:"revision"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("packages",nargs="*",type=int,default=None)
    a=p.parse_args()
    if set(a.packages)-PACKAGES.keys():
        p.error("packages must be between 13 and 18")
    binary=a.binary.resolve()
    assert hashlib.sha256(binary.read_bytes()).hexdigest()==BINARY_HASH
    failed=False
    for case in a.packages or PACKAGES:
        root=a.output.resolve()/str(case)
        root.mkdir(parents=True,exist_ok=False)
        try:
            with Engine(binary,root,120) as engine:
                dump(root/"identity.json",{"sha256":BINARY_HASH,"handshake":engine.handshake,
                     "version":engine.cli("version").strip()})
                result=importlib.import_module(PACKAGES[case]).package(engine)
        except Exception as error:
            traceback.print_exc()
            result={"harness_error":repr(error)}
            failed=True
        dump(root/"result.json",result)
        print(case,result.get("status",result.get("harness_error")),flush=True)
    sys.exit(int(failed))
