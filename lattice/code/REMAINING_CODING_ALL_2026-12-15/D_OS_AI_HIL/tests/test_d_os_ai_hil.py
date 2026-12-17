import os
import plistlib
import sys
import unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from core import Refused,band_for_act,is_addressable,law8_path_check,law_priority,require_addressable,zero_barrier_observe
from sol_logging import AuditLogger,redact,rotation_plan
from service_installers import ServiceConfig,hardening_check,install_plan,launchd_plist,linux_install_script,macos_install_script,render_all,systemd_unit,windows_install_script,windows_uninstall_script
from signed_updates import ML_DSA_87_SIGNATURE_BYTES,SimulationVerifier,UpdateManager,make_manifest,validate_seed
from ai_adapters import AdapterConfig,AnthropicAdapter,GenericHTTPAdapter,GoogleAdapter,OpenAIAdapter,TokenBucket,XAIAdapter,adapter_registry,make_adapter
from operator_ai import AuthenticatorInterface,OperatorAI,SimulationAuthenticator
from hil_rig import DeviceInterface,HilRig,SimulatedBoard,cdc_regression,fault_injection_suite,gray_decode,gray_encode,hil_report,soak,timing_regression
def enrolled(vendor,transport):
    config=AdapterConfig(vendor,model="test-model",base_url="https://example.invalid",credential_source="enrolled_test")
    return make_adapter(vendor,config=config,transport=transport,credential_provider=lambda:"test-credential")
class CoreTests(unittest.TestCase):
    def test_acts(self):
        self.assertEqual([is_addressable(a) for a in (0,1,255,256)],[False,True,True,False])
        with self.assertRaises(Refused):
            require_addressable(0)
        with self.assertRaises(Refused):
            require_addressable(256)
    def test_bands_and_laws(self):
        self.assertEqual(band_for_act(1),"command")
        self.assertEqual(band_for_act(255),"science")
        self.assertEqual(law_priority("earth","succession"),"earth")
        self.assertTrue(law8_path_check([8,255,256,0]))
        with self.assertRaises(Refused):
            law8_path_check([8,0])
    def test_zero_barrier_observation_only(self):
        result=zero_barrier_observe("power","902")
        self.assertTrue(176<=result["act"]<=183)
        self.assertTrue(result["observation_only"])
        self.assertFalse(result["utility_control"])
class LoggingTests(unittest.TestCase):
    def test_redaction(self):
        result=redact({"api_key":"abc","note":"Bearer abc.def","nested":{"token":"x"}})
        self.assertEqual(result["api_key"],"[REDACTED]")
        self.assertNotIn("abc.def",result["note"])
        self.assertEqual(result["nested"]["token"],"[REDACTED]")
    def test_audit_logger_and_rotation(self):
        logger=AuditLogger(16)
        logger.event("observed",{"sector":"power","api_key":"abc"})
        self.assertTrue(logger.verify())
        for family in ("linux","macos","windows"):
            self.assertIn("sink",rotation_plan(family))
        with self.assertRaises(Refused):
            rotation_plan("plan9")
class InstallerTests(unittest.TestCase):
    def test_systemd_hardening(self):
        unit=systemd_unit()
        self.assertTrue(hardening_check("linux",unit)["passed"])
        self.assertIn("User=planeomega",unit)
        self.assertNotIn("User=root",unit)
    def test_launchd_plist_parses(self):
        payload=plistlib.loads(launchd_plist().encode())
        self.assertEqual(payload["Label"],"com.planeomegaprime.node")
        self.assertFalse(payload["RunAtLoad"])
        self.assertTrue(hardening_check("macos",launchd_plist())["passed"])
    def test_windows_dry_run_default(self):
        script=windows_install_script()
        self.assertIn("DRY RUN",script)
        self.assertIn("param([switch]$Execute)",script)
        self.assertTrue(hardening_check("windows",script)["passed"])
        self.assertIn("DRY RUN",windows_uninstall_script())
    def test_shell_installers_dry_run_default(self):
        self.assertIn("DRY RUN",linux_install_script())
        self.assertIn("DRY RUN",macos_install_script())
    def test_install_plans_never_apply(self):
        for family in ("linux","macos","windows"):
            plan=install_plan(family)
            self.assertTrue(plan.dry_run)
            with self.assertRaises(Refused):
                plan.apply()
    def test_privileged_user_refused(self):
        with self.assertRaises(Refused):
            systemd_unit(ServiceConfig(user="root"))
    def test_render_all(self):
        rendered=render_all()
        self.assertEqual(len(rendered),6)
class UpdateTests(unittest.TestCase):
    def signed_manifest(self,version=2):
        manifest=make_manifest("node",version,1,b"payload-v2")
        return type(manifest)(manifest.name,manifest.version,manifest.act,manifest.payload_digest,manifest.payload_bytes,"simulation_only",b"S"*ML_DSA_87_SIGNATURE_BYTES,manifest.channel)
    def test_user_supply_signer_refused(self):
        manager=UpdateManager(1)
        with self.assertRaises(Refused):
            manager.stage(make_manifest("node",2,1,b"payload-v2"),b"payload-v2")
    def test_stage_and_commit_simulation(self):
        manager=UpdateManager(1,verifier=SimulationVerifier())
        staged=manager.stage(self.signed_manifest(),b"payload-v2")
        self.assertEqual(staged["staged_slot"],"B")
        committed=manager.commit(health_ok=True)
        self.assertEqual(committed["active_slot"],"B")
        self.assertEqual(manager.status()["floor_version"],2)
    def test_health_failure_rolls_back(self):
        manager=UpdateManager(1,verifier=SimulationVerifier())
        manager.stage(self.signed_manifest(),b"payload-v2")
        result=manager.commit(health_ok=False)
        self.assertTrue(result["rolled_back"])
        self.assertEqual(result["active_slot"],"A")
    def test_digest_and_downgrade_refused(self):
        manager=UpdateManager(1,verifier=SimulationVerifier())
        with self.assertRaises(Refused):
            manager.stage(self.signed_manifest(),b"wrong")
        with self.assertRaises(Refused):
            manager.stage(self.signed_manifest(version=1),b"payload-v2")
    def test_manual_rollback_needs_permission(self):
        manager=UpdateManager(1,verifier=SimulationVerifier())
        manager.stage(self.signed_manifest(),b"payload-v2")
        manager.commit(health_ok=True)
        with self.assertRaises(Refused):
            manager.rollback()
        result=manager.rollback(operator_permission=True)
        self.assertEqual(result["active_slot"],"A")
    def test_seed(self):
        self.assertTrue(validate_seed(b"x"*32))
        with self.assertRaises(Refused):
            validate_seed(b"x"*31)
class AdapterTests(unittest.TestCase):
    def test_registry_all_user_supply(self):
        registry=adapter_registry()
        self.assertEqual(sorted(registry),["anthropic","generic","google","openai","xai"])
        for status in registry.values():
            self.assertEqual(status["credential_source"],"USER_SUPPLY")
            self.assertTrue(status["advisory_only"])
    def test_user_supply_refused_before_transport(self):
        calls=[]
        adapter=OpenAIAdapter(transport=lambda *args:calls.append(args))
        with self.assertRaises(Refused):
            adapter.advise("advise me")
        self.assertEqual(calls,[])
    def test_openai_shape_and_no_tools(self):
        seen={}
        def transport(url,headers,body,timeout):
            seen.update(url=url,headers=headers,body=body)
            return {"status":200,"json":{"choices":[{"message":{"content":"advice"}}],"usage":{"total_tokens":3}}}
        result=enrolled("openai",transport).advise("question")
        self.assertEqual(result.text,"advice")
        self.assertFalse(result.acted)
        self.assertEqual(seen["body"]["tools"],[])
        self.assertEqual(seen["body"]["tool_choice"],"none")
        self.assertTrue(seen["url"].endswith("/v1/chat/completions"))
    def test_anthropic_shape(self):
        def transport(url,headers,body,timeout):
            self.assertIn("x-api-key",headers)
            self.assertEqual(body["tool_choice"],{"type":"none"})
            return {"status":200,"json":{"content":[{"type":"text","text":"advice"}],"usage":{}}}
        self.assertEqual(enrolled("anthropic",transport).advise("q").text,"advice")
    def test_google_shape(self):
        def transport(url,headers,body,timeout):
            self.assertIn(":generateContent",url)
            self.assertIn("x-goog-api-key",headers)
            return {"status":200,"json":{"candidates":[{"content":{"parts":[{"text":"advice"}]}}],"usageMetadata":{}}}
        self.assertEqual(enrolled("google",transport).advise("q").text,"advice")
    def test_xai_and_generic_shapes(self):
        def openai_like(url,headers,body,timeout):
            return {"status":200,"json":{"choices":[{"message":{"content":"advice"}}],"usage":{}}}
        self.assertEqual(enrolled("xai",openai_like).advise("q").vendor,"xai")
        def generic(url,headers,body,timeout):
            self.assertTrue(body["advisory_only"])
            return {"status":200,"json":{"text":"advice","usage":{}}}
        self.assertEqual(enrolled("generic",generic).advise("q").text,"advice")
    def test_tool_output_refused(self):
        def transport(url,headers,body,timeout):
            return {"status":200,"json":{"choices":[{"message":{"content":"x","tool_calls":[{"id":"1"}]}}]}}
        with self.assertRaises(Refused):
            enrolled("openai",transport).advise("q")
    def test_forbidden_roles_and_act_approve(self):
        adapter=enrolled("openai",lambda *args:{"status":200,"json":{}})
        for role in ("act","approve","law","quorum","keys","ledger","all_stop"):
            with self.assertRaises(Refused):
                adapter.advise("q",role=role)
        with self.assertRaises(Refused):
            adapter.act()
        with self.assertRaises(Refused):
            adapter.approve()
    def test_rate_limit(self):
        now=[1000.0]
        bucket=TokenBucket(2,clock=lambda:now[0])
        self.assertTrue(bucket.acquire())
        self.assertTrue(bucket.acquire())
        with self.assertRaises(Refused):
            bucket.acquire()
        now[0]+=60.0
        self.assertTrue(bucket.acquire())
    def test_retry_on_transient(self):
        attempts=[0]
        def transport(url,headers,body,timeout):
            attempts[0]+=1
            if attempts[0]<3:
                return {"status":503,"json":{}}
            return {"status":200,"json":{"choices":[{"message":{"content":"advice"}}],"usage":{}}}
        self.assertEqual(enrolled("openai",transport).advise("q").text,"advice")
        self.assertEqual(attempts[0],3)
    def test_http_endpoint_refused(self):
        config=AdapterConfig("openai",model="m",base_url="http://example.invalid",credential_source="enrolled_test")
        adapter=OpenAIAdapter(config=config,transport=lambda *args:{},credential_provider=lambda:"x")
        with self.assertRaises(Refused):
            adapter.advise("q")
class OperatorTests(unittest.TestCase):
    def test_proposal_and_chip_permission_simulation(self):
        operator=OperatorAI(1,authenticator=SimulationAuthenticator())
        proposal=operator.propose("firewall","Tighten rule",{"port":50255})
        request=operator.request_permission(proposal.proposal_id)
        self.assertEqual(request["final_permission"],"operator_physical_chip")
        permission=operator.grant_final_permission(proposal.proposal_id)
        self.assertFalse(permission["executed"])
        self.assertEqual(operator.status()["proposals"][proposal.proposal_id],"permitted_for_operator")
    def test_user_supply_authenticator_refused(self):
        operator=OperatorAI(1,authenticator=AuthenticatorInterface())
        proposal=operator.propose("patch","Patch node",{"version":2})
        operator.request_permission(proposal.proposal_id)
        with self.assertRaises(Refused):
            operator.grant_final_permission(proposal.proposal_id)
    def test_self_approval_and_execute_refused(self):
        operator=OperatorAI(1,authenticator=SimulationAuthenticator())
        proposal=operator.propose("hardening","Harden",{"setting":"x"})
        operator.request_permission(proposal.proposal_id)
        with self.assertRaises(Refused):
            operator.grant_final_permission(proposal.proposal_id,self_approved=True)
        with self.assertRaises(Refused):
            operator.execute(proposal.proposal_id)
    def test_bad_assertion_and_replay(self):
        operator=OperatorAI(1,authenticator=SimulationAuthenticator())
        proposal=operator.propose("wifi","Wifi proposal",{"ssid":"USER_SUPPLY"})
        operator.request_permission(proposal.proposal_id)
        with self.assertRaises(Refused):
            operator.grant_final_permission(proposal.proposal_id,assertion={"user_presence":True,"signature":"bad"})
        operator.grant_final_permission(proposal.proposal_id)
        with self.assertRaises(Refused):
            operator.grant_final_permission(proposal.proposal_id)
    def test_expiry_and_bad_kind(self):
        now=[100.0]
        operator=OperatorAI(1,authenticator=SimulationAuthenticator(),clock=lambda:now[0],proposal_ttl_s=10)
        with self.assertRaises(Refused):
            operator.propose("utility_control","No",{})
        proposal=operator.propose("patch","Patch",{"version":2})
        now[0]+=11
        with self.assertRaises(Refused):
            operator.request_permission(proposal.proposal_id)
class HilTests(unittest.TestCase):
    def test_device_user_supply(self):
        with self.assertRaises(Refused):
            DeviceInterface().tick()
        self.assertEqual(HilRig().summary()["cases"],0)
    def test_soak_with_power_loss(self):
        result=soak(SimulatedBoard(1),iterations=500,commit_every=50,power_loss_every=125)
        self.assertTrue(result["passed"])
        self.assertEqual(result["power_losses"],3)
        self.assertTrue(result["audit_verified"])
    def test_fault_suite(self):
        result=fault_injection_suite()
        self.assertEqual(result["summary"]["passed"],3)
        self.assertEqual(result["summary"]["failed"],0)
    def test_timing_regression(self):
        self.assertTrue(timing_regression([100]*20,baseline_p95_ns=100)["passed"])
        self.assertFalse(timing_regression([200]*20,baseline_p95_ns=100)["passed"])
    def test_cdc_regression(self):
        result=cdc_regression()
        self.assertTrue(result["passed"])
        self.assertEqual(gray_decode(gray_encode(37)),37)
        with self.assertRaises(Refused):
            cdc_regression(depth=12)
    def test_hil_report(self):
        result=hil_report()
        self.assertTrue(result["passed"])
        self.assertFalse(result["hardware_attached"])
if __name__=="__main__":
    unittest.main(verbosity=2)
