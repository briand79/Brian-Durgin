import hashlib,hmac,json,math
OMEGA=4*math.pi
PSI0=1000.0
GAMMA=0.05
TAU=20.0
UDP=50255
NODE255="Science"
MLDSA_PK=2592
MLDSA_SIG=4627
def tlv(tag,value):
    if not isinstance(tag,(bytes,bytearray)) or not tag:
        raise ValueError("tag must be non-empty bytes")
    if not isinstance(value,(bytes,bytearray)):
        raise ValueError("value must be bytes")
    if len(value)>255:
        raise ValueError("TLV value exceeds maximum length 255")
    if len(value)<128:
        return bytes(tag)+bytes([len(value)])+bytes(value)
    return bytes(tag)+bytes([0x81,len(value)])+bytes(value)
def parse(data):
    if not isinstance(data,(bytes,bytearray)):
        raise TypeError("data must be bytes")
    out={}
    i=0
    total=len(data)
    while i<total:
        start=i
        i+=1
        if data[start]&0x1f==0x1f:
            while True:
                if i>=total:
                    raise ValueError("truncated tag")
                b=data[i]
                i+=1
                if not (b&0x80):
                    break
                if i-start>4:
                    raise ValueError("tag too long")
        tag=data[start:i].hex().upper()
        if i>=total:
            raise ValueError("truncated length")
        first=data[i]
        i+=1
        if first&0x80:
            n=first&0x7f
            if n==0 or n>2:
                raise ValueError("unsupported length form")
            if i+n>total:
                raise ValueError("truncated length")
            length=int.from_bytes(data[i:i+n],"big")
            i+=n
        else:
            length=first
        if i+length>total:
            raise ValueError("truncated value")
        out[tag]=data[i:i+length]
        i+=length
    return out
def bcd_amount(cents):
    if isinstance(cents,bool) or not isinstance(cents,int) or cents<0 or cents>999999999999:
        raise ValueError("invalid cents")
    return bytes.fromhex(f"{cents:012d}")
def lattice_digest(fields):
    if not isinstance(fields,dict) or not fields:
        raise ValueError("fields must be a non-empty dict")
    for k,v in fields.items():
        if not isinstance(k,str) or not k or any(ord(ch)<32 for ch in k):
            raise ValueError("invalid field key")
        if isinstance(v,str) and any(ord(ch)<32 for ch in v):
            raise ValueError("control characters not allowed")
    canon=json.dumps(fields,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return hashlib.sha256(b"SOL-LATTICE/EMV-BIND/v1\x00"+canon).digest()
def gate(votes,harm,all_stop,atc,last_atc):
    if all_stop:
        return False
    if harm:
        return False
    if isinstance(votes,bool) or not isinstance(votes,int) or votes<7 or votes>11:
        return False
    if isinstance(atc,bool) or isinstance(last_atc,bool) or not isinstance(atc,int) or not isinstance(last_atc,int):
        return False
    if atc<0 or atc>0xFFFF or last_atc<0 or last_atc>0xFFFF or atc<=last_atc:
        return False
    return True
def arqc_model(test_key,fields):
    return hmac.new(test_key,lattice_digest(fields),hashlib.sha256).digest()[:8]
def apdu(cla,ins,p1,p2,data=b"",le=None):
    out=bytes([cla,ins,p1,p2,len(data)])+data
    if le is not None:
        out+=bytes([le])
    return out
def main():
    checks=[]
    def c(name,ok):
        checks.append((name,bool(ok)))
    c("omega",abs(OMEGA-12.566370614359172)<1e-12)
    c("psi0_gamma_tau",PSI0==1000.0 and GAMMA==0.05 and TAU==20.0)
    c("udp_node255",UDP==50255 and NODE255=="Science")
    c("mldsa_sizes",MLDSA_PK+MLDSA_SIG==7219)
    aid=bytes.fromhex("A0000000000001")
    fci=tlv(b"\x6f",tlv(b"\x84",aid)+tlv(b"\xa5",tlv(b"\x50",b"SOL LATTICE")))
    parsed=parse(fci)
    c("tlv_fci_template",list(parsed)==["6F"])
    inner=parse(parsed["6F"])
    c("tlv_aid_roundtrip",inner["84"]==aid)
    c("tlv_long_length",parse(tlv(b"\x9f\x10",bytes(200)))["9F10"]==bytes(200))
    c("amount_bcd_1299",bcd_amount(1299).hex()=="000000001299")
    select=apdu(0x00,0xa4,0x04,0x00,aid,0x00)
    c("apdu_select",select.hex().upper()=="00A4040007A000000000000100")
    gpo=apdu(0x80,0xa8,0x00,0x00,tlv(b"\x83",bytes.fromhex("000000001299")+bytes.fromhex("0840")),0x00)
    c("apdu_gpo_header",gpo[:4].hex().upper()=="80A80000")
    genac=apdu(0x80,0xae,0x80,0x00,bytes(29),0x00)
    c("apdu_generate_ac_arqc",genac[1]==0xae and genac[2]==0x80)
    fields={"amount_cents":1299,"currency":"0840","atc":7,"un":"01020304","tvr":"0000000000","pan_token":"4000000000000002"}
    c("gate_7of11",gate(7,None,False,7,6))
    c("gate_refuse_6",not gate(6,None,False,7,6))
    c("gate_refuse_law0",not gate(11,"earth",False,7,6))
    c("gate_refuse_law1",not gate(11,"plant",False,7,6))
    c("gate_refuse_all_stop",not gate(11,None,True,7,6))
    c("gate_refuse_atc_replay",not gate(11,None,False,7,7))
    key=b"test-only-ephemeral-not-a-card-key"
    ac=arqc_model(key,fields)
    c("ac_8_bytes",len(ac)==8)
    c("ac_stable",ac==arqc_model(key,fields))
    c("ac_tamper_amount",ac!=arqc_model(key,{**fields,"amount_cents":1300}))
    c("ac_tamper_un",ac!=arqc_model(key,{**fields,"un":"05060708"}))
    c("digest_domain_bound",lattice_digest(fields)!=hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).digest())
    iad=tlv(b"\x9f\x10",lattice_digest(fields)[:16])
    c("iad_carries_digest16",parse(iad)["9F10"]==lattice_digest(fields)[:16])
    passed=sum(1 for _,ok in checks if ok)
    for name,ok in checks:
        print(("PASS " if ok else "FAIL ")+name)
    print(f"{passed}/{len(checks)} PASS")
    vectors={"aid_test_only":aid.hex().upper(),"fci_hex":fci.hex().upper(),"select_apdu_hex":select.hex().upper(),"gpo_apdu_hex":gpo.hex().upper(),"generate_ac_apdu_hex":genac.hex().upper(),"fields":fields,"lattice_digest_hex":lattice_digest(fields).hex(),"ac_model_hex":ac.hex(),"note":"Test vectors only. No real PAN, no real keys, HMAC model is not EMV ARQC crypto."}
    print(json.dumps(vectors,sort_keys=True))
    return 0 if passed==len(checks) else 1
if __name__=="__main__":
    raise SystemExit(main())
