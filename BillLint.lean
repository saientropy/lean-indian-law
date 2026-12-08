import BillLint.DraftBill2026
import BillLint.RevisedBill2026
import BillLint.DpdpAct2023

/-!
# Indian Parliamentary Bill Linter (`BillLint`)

Pre-enactment formal verification for Bills before the Parliament of India,
checked directly by Lean 4's kernel against the `IndianLaw` kernel, the
Constitution of India (506 Articles), 1,568 Central Acts, and Supreme Court of
India constitutional invalidation holdings.

## Included Kernel-Verified Modules

1. `BillLint.DraftBill2026`:
   *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026* (Draft).
   Proves all **9** real-world Indian drafting faults across all **5** fault
   families (`.reference`, `.numbering`, `.wording`, `.logic`, `.outdated`) via
   `decide +kernel` and `rfl`.
2. `BillLint.RevisedBill2026`:
   *The Digital Evidence and Cyber Adjudication (Amendment) Bill, 2026* (Revised).
   Proves all **26** internal and external cross-references exist and are in force
   (`Ref.ok`), all parentheses balance, all subdivision designations are unique,
   and **zero** faults remain.
3. `BillLint.DpdpAct2023`:
   Formal lint of an enacted Act of the Parliament of India — *The Digital
   Personal Data Protection Act, 2023* (Act 22 of 2023, 44 sections, 292
   subdivisions): verifies **80** live cross-references and proves in Lean's
   kernel that Section 25 still cites the repealed Section 21 of the Indian Penal
   Code (45 of 1860) rather than Section 2(28) of the Bharatiya Nyaya Sanhita,
   2023 (45 of 2023).
-/

namespace BillLint
open IndianLaw

/-- End-to-end legislative lint contrast: the draft 2026 Bill contains 9 verified
faults across all 5 families, while the revised Bill passes with 0 faults and all
26 cross-references proved live and sound. -/
theorem flagship_demo_before_and_after :
    DraftBill2026.faults.length = 9 ∧
    DraftBill2026.faults.all Fault.ok = true ∧
    RevisedBill2026.faults = [] ∧
    RevisedBill2026.refs.all Ref.ok = true ∧
    RevisedBill2026.allClauseTexts.all (fun cs => !parensUnbalanced cs none 0) = true :=
  ⟨DraftBill2026.fault_count,
   DraftBill2026.all_faults_ok,
   RevisedBill2026.bill_no_faults,
   RevisedBill2026.bill_sound,
   RevisedBill2026.bill_parens_balanced⟩

/-- Real-world Central Act audit summary: the Digital Personal Data Protection Act, 2023
has 44 indexed sections, 80 sound cross-references, and 1 kernel-verified repealed-code
citation (Section 25 citing IPC 1860 s. 21). -/
theorem dpdp_2023_verified_audit :
    DpdpAct2023.clauses.length = 44 ∧
    DpdpAct2023.refs.all Ref.ok = true ∧
    DpdpAct2023.faults.length = 1 ∧
    DpdpAct2023.faults.all Fault.ok = true :=
  ⟨rfl,
   DpdpAct2023.valid_refs_sound,
   DpdpAct2023.fault_count,
   DpdpAct2023.all_faults_ok⟩

end BillLint
