"""N04. Isolierter Rechentest, kein Modelltest und kein Bemessungsnachweis."""
import json, hashlib
from tempfile import TemporaryDirectory
from pathlib import Path

def verify():
    # Einfeldträger, gelenkig / verschieblich gelagert. Eigengewicht vernachlässigt.
    length, load, x = 4000, 10000, 2000   # mm, N, mm
    rb = load*x/length
    ra = load-rb
    m = ra*x
    if (ra,rb,m)!=(5000,5000,10000000) or m!=rb*(length-x) or ra+rb!=load:
        raise ArithmeticError("N04: Sollwerte oder Gleichgewicht verletzt")
    return dict(case="N04",L_mm=length,P_N=load,x_mm=x,RA_N=ra,RB_N=rb,Mmax_Nmm=m,
                equilibrium=True,scope="simple_beam_symmetric_point_load_only")

def run():
    result=verify()
    data=(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n').encode('utf8')
    sha=hashlib.sha256(data).hexdigest()
    with TemporaryDirectory() as temp:
        path=Path(temp)/"n04.json"
        path.write_bytes(data)
        check=path.read_bytes()
        if hashlib.sha256(check).hexdigest()!=sha or json.loads(check)!=result:
            raise IOError("N04: Rücklesen fehlgeschlagen")
    return dict(result=result,sha256=sha,readback="PASS",model_run=False,release=False)
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
