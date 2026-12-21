# Plane Omega Prime SOC 2 Evidence Pack

PAPER ONLY. Plane Omega Prime is not SOC 2 compliant, has had no SOC 2 audit, and holds no SOC 2 certification. Nothing in this pack may be used to self-declare compliance. An independent CPA audit, live services, signed records, and operating evidence over an audit period are all still missing.

Change control ruling recorded: no change without quorum 7-of-11 and passing tests. The attestation templates in this pack are unsigned, so that control has no signed operating evidence yet.

## Exact counts

| Measure | Count or value |
| --- | --- |
| Commits scanned | 14 |
| Changes mapped to criteria | 14 |
| Distinct authors | 2 |
| File changes across commits | 369 |
| Distinct files changed | 334 |
| Criteria total | 33 |
| Criteria paper-draft | 11 |
| Criteria gap | 22 |
| Blank templates | 5 |
| Attestation templates, one per change | 14 |
| Templates total | 19 |
| Signatures present | 0 |
| Test result files found | 2 |
| Evidence files in hash-chained manifest | 21 |
| Manifest chain head | 895f1278be47ec32e78739267021cbcd6daad9b13863b0179f1429dd300662dc |
| SOC 2 compliant | false |
| SOC 2 certified | false |

## Change log

| Commit | Date | Author | Subject | Files | Criteria |
| --- | --- | --- | --- | --- | --- |
| 1d494aaa90f2 | 2026-12-17T07:29:02-06:00 | Brian Durgin | first commit | 1 | CC8.1, CC3.4, CC2.1, CC2.2 |
| 6f69a3800b68 | 2026-12-17T07:39:11-06:00 | Brian Durgin | Add Bitcoin, lattice and Q9 information | 27 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2 |
| 6908a8af8fef | 2026-12-17T07:42:00-06:00 | Brian Durgin | Add Bitcoin lattice Q9 code | 2 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2 |
| d7621d508477 | 2026-12-17T07:43:32-06:00 | Brian Durgin | Add full lattice Clean Omega code | 242 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |
| 2e19bbb4258d | 2026-12-17T07:45:08-06:00 | Brian Durgin | Move lattice master into code | 2 | CC8.1, CC3.4, CC6.7, CC5.2, CC5.3 |
| aeb825b8162e | 2026-12-17T07:46:43-06:00 | Brian Durgin | Move lattice sheets into cheat-sheets folder | 36 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 9a48bbfa0341 | 2026-12-17T08:00:40-06:00 | Brian Durgin | Add Q9 code and all-in-one cheat sheet | 6 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |
| 162e7d73a2d3 | 2026-12-17T08:00:42-06:00 | Brian Durgin | Remove pycache | 1 | CC8.1, CC3.4, CC6.7, CC5.2, CC5.3 |
| be6cde9879ca | 2026-12-17T08:02:14-06:00 | Brian Durgin | Q9 sheets folder and code folder | 13 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 5e02c3864da5 | 2026-12-17T08:14:58-06:00 | Brian | Bitcoin cheat-sheets and code folders | 6 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 22f93fc28163 | 2026-12-17T08:16:13-06:00 | Brian | Update README folder layout | 1 | CC8.1, CC3.4, CC2.1, CC2.2, CC5.3 |
| 29cbeb2a52eb | 2026-12-18T12:36:45+00:00 | Brian Durgin | Fix negative test fails: Q9 advisory, Bitcoin band, I16, IP overlay | 3 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2 |
| db2fcddffbf2 | 2026-12-18T12:45:08+00:00 | Brian Durgin | Fix Grok audit fails, Gyroscope Balance rename | 8 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| f740aec44d32 | 2026-12-18T16:05:32+00:00 | Brian Durgin | Advanced coding: integrated simulator, C ML-DSA-87 verify, proofs and 120k fuzz | 21 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |

## Criteria mapping

| Criterion | Name | Status | Basis in this pack | Evidence still missing |
| --- | --- | --- | --- | --- |
| CC1.1 | Integrity and ethical values | gap | No signed code of conduct on file | Signed conduct and ethics evidence |
| CC1.2 | Board oversight | gap | No board or oversight body evidence | Oversight minutes and independence records |
| CC1.3 | Structure, authority and responsibility | gap | No organisation chart or authority matrix on file | Approved structure and authority records |
| CC1.4 | Competence and human resources | gap | Blank HR template only | Hiring, training and competence records |
| CC1.5 | Accountability for control duties | gap | No signed accountability assignments | Signed role accountability records |
| CC2.1 | Quality of control information | paper-draft | This evidence pack and hash-chained manifest | Operating evidence over an audit period |
| CC2.2 | Internal communication | paper-draft | Change log and attestation templates | Records that communications occurred and were received |
| CC2.3 | External communication | gap | No external communication records | Customer and regulator communication records |
| CC3.1 | Specified objectives | paper-draft | Criteria mapping states paper objectives | Management-approved objectives |
| CC3.2 | Risk identification and analysis | gap | No live risk register on file | Maintained risk register with owners and dates |
| CC3.3 | Fraud risk assessment | gap | No fraud risk assessment on file | Documented fraud risk assessment |
| CC3.4 | Assessing change in risk | paper-draft | Git change log mapped per commit | Risk review records tied to each change |
| CC4.1 | Monitoring activities | paper-draft | Test result summaries and manifest verification | Ongoing monitoring over an audit period |
| CC4.2 | Evaluating and communicating deficiencies | gap | No deficiency log or escalation records | Deficiency evaluations and escalation records |
| CC5.1 | Selecting control activities | paper-draft | Ruling recorded: quorum 7-of-11 plus passing tests | Evidence the control operated for each change |
| CC5.2 | Technology general controls | paper-draft | Hash chain and repository history controls described | Live system configuration and operation evidence |
| CC5.3 | Policies and procedures deployment | gap | Draft templates only, none approved or deployed | Approved policies with deployment evidence |
| CC6.1 | Logical access security | gap | Blank access review template only | Live identity and access configuration evidence |
| CC6.2 | User registration and authorisation | gap | No account provisioning records | Provisioning approvals and account records |
| CC6.3 | Access removal and modification | gap | No deprovisioning records | Access change and removal records |
| CC6.4 | Physical access restriction | gap | No facility access evidence | Physical access logs and reviews |
| CC6.5 | Protection on discontinuation | gap | No asset disposal or data destruction records | Disposal and destruction certificates |
| CC6.6 | Boundary protection | gap | No live network boundary evidence | Firewall and boundary configuration evidence |
| CC6.7 | Transmission and movement protection | paper-draft | Cryptographic design in repository code | Live transmission configuration and key evidence |
| CC6.8 | Malware prevention and detection | gap | No endpoint or malware tooling evidence | Tooling configuration and alert records |
| CC7.1 | Configuration and vulnerability management | paper-draft | Test result files summarised with hashes | Vulnerability scans and remediation records |
| CC7.2 | Anomaly detection and monitoring | paper-draft | Simulation test summaries only | Live monitoring alerts and triage records |
| CC7.3 | Incident evaluation | gap | Blank incident template only | Evaluated incident records |
| CC7.4 | Incident response | gap | Blank incident template only | Response records with timelines |
| CC7.5 | Incident recovery | gap | No recovery or restore test records | Recovery plans and restore test evidence |
| CC8.1 | Change management | paper-draft | Every commit mapped with a quorum and test attestation template | Signed 7-of-11 quorum and linked passing tests per change |
| CC9.1 | Vendor and business partner risk | gap | Blank vendor template only | Vendor risk assessments |
| CC9.2 | Vendor assessment and monitoring | gap | No vendor reviews on file | Vendor monitoring records and reports |

## Test result files

| File | Top status | Passed true | Passed false | Totals passed | Totals failed | Failures listed | SHA256 start |
| --- | --- | --- | --- | --- | --- | --- | --- |
| proofs/results.json | pass | 0 | 0 | 0 | 0 | 0 | ea4de31cf75be8d9 |
| simulator/results.json | not stated | 11377 | 0 | 11377 | 0 | 0 | 8729621bb07fd590 |

These are local simulation and proof result files. They are not linked to individual commits in this pack and they are not SOC 2 operating evidence.

## Templates and gaps

| Template file | Status |
| --- | --- |
| evidence/attestations/162e7d73a2d3.md | blank or unsigned, gap |
| evidence/attestations/1d494aaa90f2.md | blank or unsigned, gap |
| evidence/attestations/22f93fc28163.md | blank or unsigned, gap |
| evidence/attestations/29cbeb2a52eb.md | blank or unsigned, gap |
| evidence/attestations/2e19bbb4258d.md | blank or unsigned, gap |
| evidence/attestations/5e02c3864da5.md | blank or unsigned, gap |
| evidence/attestations/6908a8af8fef.md | blank or unsigned, gap |
| evidence/attestations/6f69a3800b68.md | blank or unsigned, gap |
| evidence/attestations/9a48bbfa0341.md | blank or unsigned, gap |
| evidence/attestations/aeb825b8162e.md | blank or unsigned, gap |
| evidence/attestations/be6cde9879ca.md | blank or unsigned, gap |
| evidence/attestations/d7621d508477.md | blank or unsigned, gap |
| evidence/attestations/db2fcddffbf2.md | blank or unsigned, gap |
| evidence/attestations/f740aec44d32.md | blank or unsigned, gap |
| evidence/templates/access_review.md | blank or unsigned, gap |
| evidence/templates/hr_record.md | blank or unsigned, gap |
| evidence/templates/incident_record.md | blank or unsigned, gap |
| evidence/templates/retention_record.md | blank or unsigned, gap |
| evidence/templates/vendor_review.md | blank or unsigned, gap |

## Gaps paper cannot close

- No live services running under observation for an audit period
- No signed quorum 7-of-11 attestations for any change
- No passing test run linked to each exact commit
- No access review, provisioning, or deprovisioning evidence
- No HR, training, or conduct acknowledgement records
- No vendor risk assessments or vendor monitoring records
- No incident, recovery, or restore test records
- No approved and deployed policies
- No independent CPA audit and no certification

## Hash-chained manifest

Manifest file: evidence/manifest.json. Entries: 21. Chain head: 895f1278be47ec32e78739267021cbcd6daad9b13863b0179f1429dd300662dc. Recompute each file SHA256, then each entry hash from the previous hash, path, and file hash, to verify the chain. The manifest covers the evidence files listed in it; this pack and results.json carry the chain head and are not inside their own chain.
