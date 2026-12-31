import hashlib
import statistics
from dataclasses import dataclass,field
from core import AuditChain,Refused,canonical_json,require_addressable
class DeviceInterface:
    def reset(self):
        raise Refused("HIL device is USER_SUPPLY; no board is attached in this package")
    def tick(self):
        raise Refused("HIL device is USER_SUPPLY; no board is attached in this package")
    def inject_power_loss(self):
        raise Refused("HIL device is USER_SUPPLY; no board is attached in this package")
    def inject_tamper(self):
        raise Refused("HIL device is USER_SUPPLY; no board is attached in this package")
@dataclass
class SimulatedBoard(DeviceInterface):
    act:int=1
    powered:bool=True
    tampered:bool=False
    all_stop:bool=False
    zeroized:bool=False
    watchdog_ticks:int=0
    committed:list=field(default_factory=list)
    volatile:list=field(default_factory=list)
    audit:AuditChain=field(default_factory=AuditChain)
    boot_count:int=0
    def __post_init__(self):
        require_addressable(self.act)
    def reset(self):
        self.powered=True
        self.boot_count+=1
        self.volatile=[]
        if self.tampered:
            self.all_stop=True
        self.audit.append({"event":"boot","act":self.act,"boot_count":self.boot_count,"tampered":self.tampered,"simulation":True})
        return self.state()
    def tick(self,record=None):
        if not self.powered:
            raise Refused("board has no power")
        if self.zeroized:
            raise Refused("zeroized board cannot tick")
        if self.all_stop:
            raise Refused("board is in all-stop")
        self.watchdog_ticks+=1
        if record is not None:
            self.volatile.append(dict(record))
        return self.watchdog_ticks
    def commit(self):
        if not self.powered:
            raise Refused("board has no power")
        moved=0
        for record in self.volatile:
            self.audit.append(record)
            self.committed.append(record)
            moved+=1
        self.volatile=[]
        return moved
    def inject_power_loss(self):
        lost=len(self.volatile)
        self.powered=False
        self.volatile=[]
        return {"powered":False,"volatile_records_lost":lost,"committed_records":len(self.committed),"audit_verified":self.audit.verify()}
    def restore_power(self):
        return self.reset()
    def inject_tamper(self):
        self.tampered=True
        self.all_stop=True
        self.volatile=[]
        self.audit.append({"event":"tamper","act":self.act,"all_stop":True,"simulation":True})
        return self.state()
    def clear_tamper_with_operator_permission(self,operator_permission=False):
        if not operator_permission:
            raise Refused("tamper clear needs operator permission")
        self.tampered=False
        self.all_stop=False
        self.audit.append({"event":"tamper_cleared","act":self.act,"simulation":True})
        return self.state()
    def zeroize(self,operator_permission=False):
        if not operator_permission:
            raise Refused("zeroize needs operator permission")
        self.zeroized=True
        self.all_stop=True
        self.volatile=[]
        return self.state()
    def state(self):
        return {"act":self.act,"powered":self.powered,"tampered":self.tampered,"all_stop":self.all_stop,"zeroized":self.zeroized,"watchdog_ticks":self.watchdog_ticks,"committed":len(self.committed),"volatile":len(self.volatile),"boot_count":self.boot_count,"audit_verified":self.audit.verify(),"simulation":True,"hardware_attached":False}
class HilRig:
    def __init__(self,device=None):
        self.device=device or DeviceInterface()
        self.results=[]
    def run_case(self,name,fn):
        try:
            detail=fn()
            result={"case":name,"passed":True,"detail":detail}
        except Exception as error:
            result={"case":name,"passed":False,"detail":str(error)}
        self.results.append(result)
        return result
    def summary(self):
        passed=sum(1 for item in self.results if item["passed"])
        return {"cases":len(self.results),"passed":passed,"failed":len(self.results)-passed,"hardware_attached":isinstance(self.device,SimulatedBoard) is False and type(self.device) is not DeviceInterface,"simulation":isinstance(self.device,SimulatedBoard)}
def soak(board,iterations=1000,commit_every=100,power_loss_every=0):
    if iterations<1 or iterations>1000000:
        raise Refused("soak iterations must be between 1 and 1000000")
    if commit_every<1:
        raise Refused("commit interval must be positive")
    board.reset()
    power_losses=0
    for index in range(iterations):
        board.tick({"event":"soak","index":index,"act":board.act})
        if (index+1)%commit_every==0:
            board.commit()
        if power_loss_every and (index+1)%power_loss_every==0 and index+1<iterations:
            board.inject_power_loss()
            power_losses+=1
            board.restore_power()
    board.commit()
    state=board.state()
    return {"iterations":iterations,"power_losses":power_losses,"committed":state["committed"],"watchdog_ticks":state["watchdog_ticks"],"audit_verified":state["audit_verified"],"passed":state["audit_verified"] and state["committed"]>=iterations-power_losses*commit_every}
def fault_injection_suite(board=None):
    board=board or SimulatedBoard()
    rig=HilRig(board)
    def power_loss_case():
        board.reset()
        board.tick({"event":"before_loss","act":board.act})
        board.commit()
        board.tick({"event":"volatile_only","act":board.act})
        result=board.inject_power_loss()
        assert result["volatile_records_lost"]==1
        assert result["committed_records"]>=1
        assert result["audit_verified"]
        board.restore_power()
        return result
    def tamper_case():
        result=board.inject_tamper()
        assert result["all_stop"] and result["tampered"]
        try:
            board.tick()
            raise AssertionError("tampered board ticked")
        except Refused:
            pass
        board.clear_tamper_with_operator_permission(operator_permission=True)
        return result
    def zeroize_case():
        other=SimulatedBoard(board.act)
        other.reset()
        result=other.zeroize(operator_permission=True)
        assert result["zeroized"]
        return result
    rig.run_case("power_loss_preserves_committed",power_loss_case)
    rig.run_case("tamper_forces_all_stop",tamper_case)
    rig.run_case("zeroize_latches",zeroize_case)
    return {"results":rig.results,"summary":rig.summary()}
def percentile(values,fraction):
    if not values:
        raise Refused("timing samples are required")
    ordered=sorted(values)
    index=min(len(ordered)-1,max(0,int(round(fraction*(len(ordered)-1)))))
    return ordered[index]
def timing_regression(samples_ns,baseline_p95_ns,budget_ratio=1.10):
    if baseline_p95_ns<=0 or budget_ratio<1.0:
        raise Refused("timing baseline and budget ratio must be positive")
    if any(value<0 for value in samples_ns):
        raise Refused("timing samples cannot be negative")
    p50=percentile(samples_ns,0.50)
    p95=percentile(samples_ns,0.95)
    p99=percentile(samples_ns,0.99)
    budget=baseline_p95_ns*budget_ratio
    return {"count":len(samples_ns),"mean_ns":statistics.fmean(samples_ns),"p50_ns":p50,"p95_ns":p95,"p99_ns":p99,"max_ns":max(samples_ns),"baseline_p95_ns":baseline_p95_ns,"budget_p95_ns":budget,"passed":p95<=budget}
def gray_encode(value):
    if value<0:
        raise Refused("gray value cannot be negative")
    return value^(value>>1)
def gray_decode(value):
    result=0
    while value:
        result^=value
        value>>=1
    return result
def hamming_distance(first,second):
    return bin(first^second).count("1")
class TwoFlopSynchronizer:
    def __init__(self,source_period_ns,dest_period_ns):
        if source_period_ns<=0 or dest_period_ns<=0:
            raise Refused("clock periods must be positive")
        self.source_period_ns=source_period_ns
        self.dest_period_ns=dest_period_ns
        self.stage1=0
        self.stage2=0
    def step(self,value):
        self.stage2=self.stage1
        self.stage1=1 if value else 0
        return self.stage2
    def latency_bounds_ns(self):
        return {"min_ns":self.dest_period_ns,"max_ns":2*self.dest_period_ns,"stages":2}
class ThreeFlopSynchronizer:
    def __init__(self,source_period_ns,dest_period_ns,initial=0):
        if source_period_ns<=0 or dest_period_ns<=0:
            raise Refused("clock periods must be positive")
        self.source_period_ns=source_period_ns
        self.dest_period_ns=dest_period_ns
        self.stage1=1 if initial else 0
        self.stage2=self.stage1
        self.stage3=self.stage1
    def step(self,value):
        self.stage3=self.stage2
        self.stage2=self.stage1
        self.stage1=1 if value else 0
        return self.stage3
    def latency_bounds_ns(self):
        return {"min_ns":2*self.dest_period_ns,"max_ns":3*self.dest_period_ns,"stages":3}
class StrobeCapture:
    def __init__(self,width,stages):
        if width<1:
            raise Refused("capture width must be positive")
        if stages not in (2,3):
            raise Refused("strobe capture stages must be 2 or 3")
        self.width=width
        self.stages=stages
        self.mask=(1<<width)-1
        self.chain=[0]*stages
        self.previous=0
        self.data=0
    def step(self,strobe,data):
        level=self.chain[-1]
        rising=level==1 and self.previous==0
        self.previous=level
        self.chain=[1 if strobe else 0]+self.chain[:-1]
        if rising:
            self.data=data&self.mask
            return True
        return False
class ResetSync:
    def __init__(self):
        self.chain=15
    def asserted(self):
        return bool(self.chain&8)
    def release_inputs(self,rst_n,pll_lock):
        if not rst_n or not pll_lock:
            self.chain=15
        return self.asserted()
    def step(self,rst_n=True,pll_lock=True):
        if not rst_n or not pll_lock:
            self.chain=15
        else:
            self.chain=(self.chain&7)<<1
        return self.asserted()
def cdc_regression(depth=16,source_period_ns=40,dest_period_ns=10):
    if depth<2 or depth&(depth-1):
        raise Refused("CDC FIFO depth must be a power of two")
    checks=[]
    for value in range(depth*2):
        encoded=gray_encode(value)
        checks.append(gray_decode(encoded)==value)
        if value:
            checks.append(hamming_distance(gray_encode(value-1),encoded)==1)
    sync=TwoFlopSynchronizer(source_period_ns,dest_period_ns)
    outputs=[sync.step(value) for value in (1,1,0,0,1,1)]
    checks.append(outputs==[0,1,1,0,0,1])
    bounds=sync.latency_bounds_ns()
    checks.append(bounds["max_ns"]==2*dest_period_ns)
    write_ptr=gray_encode(depth)
    read_ptr=gray_encode(0)
    full=(write_ptr^read_ptr)==gray_encode(depth)
    checks.append(full)
    option_c=[]
    sync3=ThreeFlopSynchronizer(source_period_ns,dest_period_ns)
    outputs3=[sync3.step(value) for value in (1,1,0,0,1,1)]
    option_c.append(outputs3==[0,0,1,1,0,0])
    bounds3=sync3.latency_bounds_ns()
    option_c.append(bounds3=={"min_ns":2*dest_period_ns,"max_ns":3*dest_period_ns,"stages":3})
    mesh=ThreeFlopSynchronizer(source_period_ns,dest_period_ns,initial=1)
    option_c.append([mesh.step(value) for value in (1,0,0,0)]==[1,1,1,0])
    refused=False
    try:
        ThreeFlopSynchronizer(0,dest_period_ns)
    except Refused:
        refused=True
    option_c.append(refused)
    sol=StrobeCapture(9,3)
    idle=[sol.step(0,0) for _ in range(6)]
    option_c.append(not any(idle) and sol.data==0)
    hits=[index for index in range(8) if sol.step(1,(1<<8)|0xA5)]
    option_c.append(hits==[3] and sol.data==((1<<8)|0xA5))
    held=[sol.step(1,0) for _ in range(4)]
    option_c.append(not any(held) and sol.data==((1<<8)|0xA5))
    for _ in range(4):
        sol.step(0,0x1FF)
    option_c.append(sol.data==((1<<8)|0xA5))
    hits2=[index for index in range(8) if sol.step(1,0x05A)]
    option_c.append(hits2==[3] and sol.data==0x05A)
    adc=StrobeCapture(20,2)
    hits3=[index for index in range(6) if adc.step(1,(0x5<<16)|0xBEEF)]
    option_c.append(hits3==[2] and adc.data==((0x5<<16)|0xBEEF))
    option_c.append(adc.data>>16==0x5 and adc.data&0xFFFF==0xBEEF)
    wide=StrobeCapture(20,2)
    for _ in range(6):
        wide.step(1,(1<<20)|0x12345)
    option_c.append(wide.data==0x12345)
    reset=ResetSync()
    option_c.append(reset.asserted())
    release=[reset.step() for _ in range(4)]
    option_c.append(release==[True,True,True,False])
    reset2=ResetSync()
    reset2.step()
    reset2.step()
    option_c.append(reset2.release_inputs(False,True) and reset2.asserted())
    reset3=ResetSync()
    reset3.step()
    reset3.step()
    option_c.append(reset3.release_inputs(True,False) and reset3.asserted())
    release3=[reset3.step() for _ in range(4)]
    option_c.append(release3==[True,True,True,False])
    combined=checks+option_c
    return {"depth":depth,"source_period_ns":source_period_ns,"dest_period_ns":dest_period_ns,"checks":len(combined),"baseline_checks":len(checks),"option_c_checks":len(option_c),"passed":all(combined),"baseline_passed":all(checks),"option_c_passed":all(option_c),"latency_bounds_ns":bounds,"synchronizer_outputs":outputs,"three_flop_outputs":outputs3,"three_flop_latency_bounds_ns":bounds3,"note":"model regression only; CDC scheme ruled by Brian Durgin: Option C hybrid tiered, signed off 2026-12-31 (PR 132) - 2-FF telemetry and host I/O, 3-FF safety control and authentication, strobe-qualified Sol Lattice and ADC capture, asynchronous-assert synchronous-deassert reset; nothing has run on silicon"}
def hil_report(board=None):
    board=board or SimulatedBoard()
    soak_result=soak(board,iterations=1000,commit_every=100,power_loss_every=250)
    faults=fault_injection_suite(SimulatedBoard(board.act))
    timing=timing_regression([100,105,98,102,110,99,101,103,107,100],baseline_p95_ns=110)
    cdc=cdc_regression()
    passed=soak_result["passed"] and faults["summary"]["failed"]==0 and timing["passed"] and cdc["passed"]
    return {"soak":soak_result,"faults":faults,"timing":timing,"cdc":cdc,"passed":passed,"hardware_attached":False,"simulation":True}
