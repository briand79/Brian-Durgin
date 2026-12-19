import time, unittest
from security_ops_integration import *
NOW=1_800_000_000.0
def env(p,src=20,dst=30,nonce=1,issued=NOW,payload="x"):
    return sign_sim(Envelope(src,dst,payload,nonce,issued),p.key)
class T(unittest.TestCase):
    def test_bands_all_acts(self):
        for a in range(1,256): self.assertIsNotNone(band_of(a)[3])
        self.assertEqual([band_of(a)[3] for a in (1,16,96,166,216,246)],[8,16,96,168,216,246])
        with self.assertRaises(ValueError): band_of(257)
    def test_law3_last(self):
        self.assertEqual(eight_laws({3:True,0:True}),(False,0))
        self.assertEqual(eight_laws({3:True}),(False,3)); self.assertEqual(eight_laws({}),(True,None))
    def test_pipeline_happy_and_receipt(self):
        p=Pipeline(); r=p.deliver(env(p),now=NOW)
        self.assertTrue(r["delivered"]); self.assertEqual(r["receipt"]["vlan"],16); self.assertTrue(p.log.verify())
    def test_sol_zero_never_routable(self):
        p=Pipeline()
        for s,d in [(0,30),(20,0),(256,30),(20,256)]:
            self.assertFalse(p.deliver(env(p,s,d,nonce=s*1000+d),now=NOW)["delivered"])
    def test_replay_ttl_tamper_revoked_allstop(self):
        p=Pipeline(); e=env(p); self.assertTrue(p.deliver(e,now=NOW)["delivered"])
        self.assertIn("replay",p.deliver(e,now=NOW)["reason"])
        self.assertIn("TTL",p.deliver(env(p,nonce=2,issued=NOW-301),now=NOW)["reason"])
        bad=env(p,nonce=3); bad.payload="tampered"
        self.assertIn("signature",p.deliver(bad,now=NOW)["reason"])
        p.revoked.add(20); self.assertIn("revoked",p.deliver(env(p,nonce=4),now=NOW)["reason"])
        p2=Pipeline(); p2.all_stop=True
        self.assertIn("all-stop",p2.deliver(env(p2),now=NOW)["reason"])
    def test_cross_vlan_quorum(self):
        p=Pipeline()  # Monitoring 20 -> Command 5 needs quorum 7
        self.assertFalse(p.deliver(env(p,20,5,nonce=1),now=NOW,quorum=6)["delivered"])
        self.assertTrue(p.deliver(env(p,20,5,nonce=2),now=NOW,quorum=7)["delivered"])
        self.assertTrue(p.deliver(env(p,20,250,nonce=3),now=NOW,quorum=0)["delivered"])  # Science not critical-listed
    def test_law_deny_and_q9_fail_closed_never_authorizes(self):
        p=Pipeline()
        self.assertIn("Law 1",p.deliver(env(p,nonce=1),now=NOW,law_flags={1:True})["reason"])
        for adv in ("disagree","timeout","unavailable"):
            self.assertIn("fail closed",p.deliver(env(p,nonce=hash(adv)%9999+10),now=NOW,q9_advisory=adv)["reason"])
        # Q9 agree cannot override a law violation
        self.assertFalse(p.deliver(env(p,nonce=99),now=NOW,law_flags={0:True},q9_advisory="agree")["delivered"])
    def test_ledger_tamper_detected(self):
        p=Pipeline(); p.deliver(env(p),now=NOW); p.log.rows[0]["detail"]={"forged":True}
        self.assertFalse(p.log.verify())
    def test_siem(self):
        p=Pipeline()
        for i in range(5): p.deliver(env(p,0,30,nonce=i),now=NOW)
        alerts=siem_scan(p.log.rows); self.assertTrue(any(a["severity"]=="high" for a in alerts))
        p.log.append("ZEROIZE","operator",{}); self.assertTrue(any(a["severity"]=="critical" for a in siem_scan(p.log.rows)))
    def test_change_segregation_quorum_rollback(self):
        c=Change("CHG-1","brian",critical=True,rollback="restore prior master")
        with self.assertRaises(ValueError): c.approve("brian")
        for i in range(6): self.assertEqual(c.approve(f"approver{i}"),"draft")
        self.assertEqual(c.approve("approver6"),"approved"); self.assertEqual(c.apply(),"applied")
        c2=Change("CHG-2","a",critical=False,rollback="")
        c2.approve("b"); self.assertNotEqual(c2.state,"approved")
        with self.assertRaises(ValueError): c2.apply()
    def test_incident_flow(self):
        i=Incident("INC-1","high")
        with self.assertRaises(ValueError): i.advance("closed")
        for s in INCIDENT_FLOW[1:]: i.advance(s)
        self.assertEqual(i.state,"closed")
    def test_access_vuln_vendor_risk_retention(self):
        f=access_review([{"identity":"act:5","band":"Command","last_used":NOW-100*86400,"quorum_member":False,"shared":True}],NOW)
        self.assertEqual(len(f),3)
        self.assertEqual(vuln_overdue([{"id":"V1","severity":"critical","found":NOW-8*86400,"state":"open"},
                                       {"id":"V2","severity":"low","found":NOW-8*86400,"state":"open"}],NOW),["V1"])
        self.assertEqual(len(vendor_check({"holds_keys":True,"can_act_alone":True,"reviewed":False})),3)
        self.assertEqual(risk_score(5,4)["rating"],"critical"); self.assertEqual(risk_score(1,1)["rating"],"low")
        self.assertFalse(retention_ok("key_material",1)); self.assertTrue(retention_ok("public",99999))
    def test_backup_restore_rpo(self):
        m=backup_manifest({"ledger":"abc","config":"xyz"})
        self.assertTrue(restore_verify(m,{"ledger":"abc","config":"xyz"}))
        self.assertFalse(restore_verify(m,{"ledger":"tampered","config":"xyz"}))
        self.assertTrue(rpo_ok(NOW-3600,NOW)); self.assertFalse(rpo_ok(NOW-25*3600,NOW))
    def test_soc2_map_honest(self):
        m=evidence_manifest()
        self.assertIn("NOT SOC 2 compliant",m["status"]); self.assertFalse(m["simulated_records_are_audit_evidence"])
        self.assertEqual(len(m["criteria"]),13)
        for v in m["criteria"].values(): self.assertTrue(v["have_paper_sim"] and v["missing_live"])
if __name__=="__main__": unittest.main(verbosity=2)
