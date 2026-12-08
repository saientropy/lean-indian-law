import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.Act2294.Index
import IndianLaw.Central.Idx.Act2294.S0
import IndianLaw.Central.Idx.Act2295.Index
import IndianLaw.Central.Idx.Act2295.S0
import IndianLaw.Central.Idx.Act2315.Index
import IndianLaw.Central.Idx.Act2315.S0
import IndianLaw.Central.Idx.Act2317.Index
import IndianLaw.Central.Idx.Act2317.S0
import IndianLaw.Central.Idx.Act2322.Index
import IndianLaw.Central.Idx.Act2322.S0
import IndianLaw.Central.Idx.Act2328.Index
import IndianLaw.Central.Idx.Act2328.S0
import IndianLaw.Central.Idx.Act2344.Index
import IndianLaw.Central.Idx.Act2344.S0
import IndianLaw.Central.Idx.Act2371.Index
import IndianLaw.Central.Idx.Act2371.S0
import IndianLaw.Central.Idx.Act2385.Index
import IndianLaw.Central.Idx.Act2385.S0
import IndianLaw.Central.Idx.Act2393.Index
import IndianLaw.Central.Idx.Act2393.S0
import IndianLaw.Central.Idx.Act2401.Index
import IndianLaw.Central.Idx.Act2403.Index
import IndianLaw.Central.Idx.Act2403.S0
import IndianLaw.Central.S56
import IndianLaw.Central.S62

/-! Fault proof shard `IndianLaw.Faults.Central.DanglingRef.F26` (16 `danglingRef` fault(s)). -/

namespace IndianLaw.Faults.Central.DanglingRef.F26
open IndianLaw

/-- /in/central/IND_central_2294/s2: Intra-Act citation "section 25" points to non-existent s.25 (complete Act with 29 sections, max 31). -/
noncomputable def f_6e60d2ac6934 : Fault := { id := "6e60d2ac6934", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2294.S0.«s2», "", none⟩, words := "section 25", evidence := .notAmong "25" "IND_central_2294 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Intra-Act citation \"section 25\" points to non-existent s.25 (complete Act with 29 sections, max 31)." }
/-- /in/central/IND_central_2294/s28: Intra-Act citation "section 25" points to non-existent s.25 (complete Act with 29 sections, max 31). -/
noncomputable def f_fc46dcd2244e : Fault := { id := "fc46dcd2244e", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2294.S0.«s28», "", none⟩, words := "section 25", evidence := .notAmong "25" "IND_central_2294 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Intra-Act citation \"section 25\" points to non-existent s.25 (complete Act with 29 sections, max 31)." }
/-- /in/central/IND_central_2388/s70: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_9487bc22b7bd : Fault := { id := "9487bc22b7bd", kind := .danglingRef, site := ⟨IndianLaw.Central.S62.«IND_central_2388__s70», "", none⟩, words := "section 11 of the Cattle-trespass Act, 1871 (1 of 1871)", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/central/IND_central_2295/s12: Intra-Act citation "section 11" points to non-existent s.11 (complete Act with 16 sections, max 16). -/
noncomputable def f_44430177e8e4 : Fault := { id := "44430177e8e4", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2295.S0.«s12», "", none⟩, words := "section 11", evidence := .notAmong "11" "IND_central_2295 (IND_central_2295)" IndianLaw.Central.Idx.Act2295.index 0 1, note := "Intra-Act citation \"section 11\" points to non-existent s.11 (complete Act with 16 sections, max 16)." }
/-- /in/central/IND_central_2315/s9: Intra-Act citation "section 46" points to non-existent s.46 (complete Act with 11 sections, max 10). -/
noncomputable def f_965d48a5d64b : Fault := { id := "965d48a5d64b", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2315.S0.«s9», "", none⟩, words := "section 46", evidence := .notAmong "46" "IND_central_2315 (IND_central_2315)" IndianLaw.Central.Idx.Act2315.index 0 1, note := "Intra-Act citation \"section 46\" points to non-existent s.46 (complete Act with 11 sections, max 10)." }
/-- /in/central/IND_central_2317/s11: Intra-Act citation "section 13" points to non-existent s.13 (complete Act with 14 sections, max 15). -/
noncomputable def f_a1cddd63b7ff : Fault := { id := "a1cddd63b7ff", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2317.S0.«s11», "", none⟩, words := "section 13", evidence := .notAmong "13" "IND_central_2317 (IND_central_2317)" IndianLaw.Central.Idx.Act2317.index 0 1, note := "Intra-Act citation \"section 13\" points to non-existent s.13 (complete Act with 14 sections, max 15)." }
/-- /in/central/IND_central_2322/s3: Intra-Act citation "section 2A" points to non-existent s.2A (complete Act with 8 sections, max 8). -/
noncomputable def f_d77f3e092e06 : Fault := { id := "d77f3e092e06", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2322.S0.«s3», "", none⟩, words := "section 2A", evidence := .notAmong "2A" "IND_central_2322 (IND_central_2322)" IndianLaw.Central.Idx.Act2322.index 0 1, note := "Intra-Act citation \"section 2A\" points to non-existent s.2A (complete Act with 8 sections, max 8)." }
/-- /in/central/IND_central_2328/s30: Intra-Act citation "section 42" points to non-existent s.42 (complete Act with 33 sections, max 30). -/
noncomputable def f_a856ac17f012 : Fault := { id := "a856ac17f012", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2328.S0.«s30», "", none⟩, words := "section 42", evidence := .notAmong "42" "IND_central_2328 (IND_central_2328)" IndianLaw.Central.Idx.Act2328.index 0 1, note := "Intra-Act citation \"section 42\" points to non-existent s.42 (complete Act with 33 sections, max 30)." }
/-- /in/central/IND_central_2344/s43: Intra-Act citation "section 207" points to non-existent s.207 (complete Act with 71 sections, max 68). -/
noncomputable def f_d1d730cdbd4f : Fault := { id := "d1d730cdbd4f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2344.S0.«s43», "", none⟩, words := "section 207", evidence := .notAmong "207" "IND_central_2344 (IND_central_2344)" IndianLaw.Central.Idx.Act2344.index 0 1, note := "Intra-Act citation \"section 207\" points to non-existent s.207 (complete Act with 71 sections, max 68)." }
/-- /in/central/IND_central_2344/s17: Intra-Act citation "section 71" points to non-existent s.71 (complete Act with 71 sections, max 68). -/
noncomputable def f_9951c8719ece : Fault := { id := "9951c8719ece", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2344.S0.«s17», "", none⟩, words := "section 71", evidence := .notAmong "71" "IND_central_2344 (IND_central_2344)" IndianLaw.Central.Idx.Act2344.index 0 1, note := "Intra-Act citation \"section 71\" points to non-existent s.71 (complete Act with 71 sections, max 68)." }
/-- /in/central/IND_central_2371/s24: Intra-Act citation "section 111" points to non-existent s.111 (complete Act with 90 sections, max 97). -/
noncomputable def f_4f01518a05ce : Fault := { id := "4f01518a05ce", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2371.S0.«s24», "", none⟩, words := "section 111", evidence := .notAmong "111" "IND_central_2371 (IND_central_2371)" IndianLaw.Central.Idx.Act2371.index 0 1, note := "Intra-Act citation \"section 111\" points to non-existent s.111 (complete Act with 90 sections, max 97)." }
/-- /in/central/IND_central_2385/s212: Intra-Act citation "section 213" points to non-existent s.213 (complete Act with 390 sections, max 390). -/
noncomputable def f_878a01e2c40a : Fault := { id := "878a01e2c40a", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2385.S0.«s212», "", none⟩, words := "section 213", evidence := .notAmong "213" "IND_central_2385 (IND_central_2385)" IndianLaw.Central.Idx.Act2385.index 0 1, note := "Intra-Act citation \"section 213\" points to non-existent s.213 (complete Act with 390 sections, max 390)." }
/-- /in/central/IND_central_2393/s53: Intra-Act citation "section 10" points to non-existent s.10 (complete Act with 70 sections, max 79). -/
noncomputable def f_a251d3e6c30a : Fault := { id := "a251d3e6c30a", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2393.S0.«s53», "", none⟩, words := "section 10", evidence := .notAmong "10" "IND_central_2393 (IND_central_2393)" IndianLaw.Central.Idx.Act2393.index 0 1, note := "Intra-Act citation \"section 10\" points to non-existent s.10 (complete Act with 70 sections, max 79)." }
/-- /in/central/IND_central_2393/s73: Intra-Act citation "section 5" points to non-existent s.5 (complete Act with 70 sections, max 79). -/
noncomputable def f_11d0a032767a : Fault := { id := "11d0a032767a", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2393.S0.«s73», "", none⟩, words := "section 5", evidence := .notAmong "5" "IND_central_2393 (IND_central_2393)" IndianLaw.Central.Idx.Act2393.index 0 1, note := "Intra-Act citation \"section 5\" points to non-existent s.5 (complete Act with 70 sections, max 79)." }
/-- /in/central/IND_central_2165/s6: Cites non-existent section 30 of The Petroleum Act, 1934 (complete Act with 26 sections, max 31). -/
noncomputable def f_c9dcbc6b3b4b : Fault := { id := "c9dcbc6b3b4b", kind := .danglingRef, site := ⟨IndianLaw.Central.S56.«IND_central_2165__s6», "", none⟩, words := "sub-section (1) of section 30 of the Petroleum Act, 1934", evidence := .notAmong "30" "The Petroleum Act, 1934 (IND_central_2401)" IndianLaw.Central.Idx.Act2401.index 0 1, note := "Cites non-existent section 30 of The Petroleum Act, 1934 (complete Act with 26 sections, max 31)." }
/-- /in/central/IND_central_2403/s3B: Intra-Act citation "sub-section (1) of Section 3A" points to non-existent s.3A (complete Act with 13 sections, max 41). -/
noncomputable def f_bbb53167e321 : Fault := { id := "bbb53167e321", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act2403.S0.«s3B», "", none⟩, words := "sub-section (1) of Section 3A", evidence := .notAmong "3A" "IND_central_2403 (IND_central_2403)" IndianLaw.Central.Idx.Act2403.index 0 1, note := "Intra-Act citation \"sub-section (1) of Section 3A\" points to non-existent s.3A (complete Act with 13 sections, max 41)." }

theorem ok0 : [f_6e60d2ac6934, f_fc46dcd2244e, f_9487bc22b7bd, f_44430177e8e4, f_965d48a5d64b, f_a1cddd63b7ff, f_d77f3e092e06, f_a856ac17f012, f_d1d730cdbd4f, f_9951c8719ece].all Fault.ok = true := by decide +kernel
theorem ok1 : [f_4f01518a05ce, f_878a01e2c40a, f_a251d3e6c30a, f_11d0a032767a, f_c9dcbc6b3b4b, f_bbb53167e321].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_6e60d2ac6934, f_fc46dcd2244e, f_9487bc22b7bd, f_44430177e8e4, f_965d48a5d64b, f_a1cddd63b7ff, f_d77f3e092e06, f_a856ac17f012, f_d1d730cdbd4f, f_9951c8719ece, f_4f01518a05ce, f_878a01e2c40a, f_a251d3e6c30a, f_11d0a032767a, f_c9dcbc6b3b4b, f_bbb53167e321]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_6e60d2ac6934, f_fc46dcd2244e, f_9487bc22b7bd, f_44430177e8e4, f_965d48a5d64b, f_a1cddd63b7ff, f_d77f3e092e06, f_a856ac17f012, f_d1d730cdbd4f, f_9951c8719ece, f_4f01518a05ce, f_878a01e2c40a, f_a251d3e6c30a, f_11d0a032767a, f_c9dcbc6b3b4b, f_bbb53167e321].all (fun f => f.evidence.proves) = true := by decide +kernel

end IndianLaw.Faults.Central.DanglingRef.F26
