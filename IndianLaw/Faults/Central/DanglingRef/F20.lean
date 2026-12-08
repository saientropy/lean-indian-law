import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.Act1616.Index
import IndianLaw.Central.Idx.Act1616.S0
import IndianLaw.Central.Idx.Act1633.Index
import IndianLaw.Central.Idx.Act1633.S0
import IndianLaw.Central.Idx.Act1644.Index
import IndianLaw.Central.Idx.Act1644.S0
import IndianLaw.Central.Idx.Act1680.Index
import IndianLaw.Central.Idx.Act16823.Index
import IndianLaw.Central.Idx.Act16823.S0
import IndianLaw.Central.Idx.Act16901.Index
import IndianLaw.Central.Idx.Act16901.S0
import IndianLaw.Central.Idx.Act16956.Index
import IndianLaw.Central.Idx.Act16956.S0
import IndianLaw.Central.Idx.Act17046.Index
import IndianLaw.Central.Idx.Act17046.S0
import IndianLaw.Central.Idx.Act1722.Index
import IndianLaw.Central.Idx.Act1722.S0
import IndianLaw.Central.Idx.Act1738.Index
import IndianLaw.Central.Idx.Act1738.S0
import IndianLaw.Central.Idx.Act1742.Index
import IndianLaw.Central.Idx.Act1742.S0
import IndianLaw.Central.Idx.Act1754.Index
import IndianLaw.Central.Idx.Act1754.S0
import IndianLaw.Central.S17

/-! Fault proof shard `IndianLaw.Faults.Central.DanglingRef.F20` (31 `danglingRef` fault(s)). -/

namespace IndianLaw.Faults.Central.DanglingRef.F20
open IndianLaw

/-- /in/central/IND_central_1616/s12: Intra-Act citation "section 254" points to non-existent s.254 (complete Act with 37 sections, max 30). -/
noncomputable def f_75e218348802 : Fault := { id := "75e218348802", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1616.S0.«s12», "", none⟩, words := "section 254", evidence := .notAmong "254" "IND_central_1616 (IND_central_1616)" IndianLaw.Central.Idx.Act1616.index 0 1, note := "Intra-Act citation \"section 254\" points to non-existent s.254 (complete Act with 37 sections, max 30)." }
/-- /in/central/IND_central_1616/s12A: Intra-Act citation "section 254" points to non-existent s.254 (complete Act with 37 sections, max 30). -/
noncomputable def f_a6be8b060e4f : Fault := { id := "a6be8b060e4f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1616.S0.«s12A», "", none⟩, words := "section 254", evidence := .notAmong "254" "IND_central_1616 (IND_central_1616)" IndianLaw.Central.Idx.Act1616.index 0 1, note := "Intra-Act citation \"section 254\" points to non-existent s.254 (complete Act with 37 sections, max 30)." }
/-- /in/central/IND_central_1633/s2: Intra-Act citation "section 100" points to non-existent s.100 (complete Act with 25 sections, max 24). -/
noncomputable def f_cd90f48d662f : Fault := { id := "cd90f48d662f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1633.S0.«s2», "", none⟩, words := "section 100", evidence := .notAmong "100" "IND_central_1633 (IND_central_1633)" IndianLaw.Central.Idx.Act1633.index 0 1, note := "Intra-Act citation \"section 100\" points to non-existent s.100 (complete Act with 25 sections, max 24)." }
/-- /in/central/IND_central_1644/s22B: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 51 sections, max 30). -/
noncomputable def f_8c5f3916f20d : Fault := { id := "8c5f3916f20d", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1644.S0.«s22B», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_1644 (IND_central_1644)" IndianLaw.Central.Idx.Act1644.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 51 sections, max 30)." }
/-- /in/central/IND_central_13053/s3: Cites non-existent section 126 of The States Reorganisation Act, 1956 (complete Act with 127 sections, max 130). -/
noncomputable def f_e24034f53ffb : Fault := { id := "e24034f53ffb", kind := .danglingRef, site := ⟨IndianLaw.Central.S17.«IND_central_13053__s3», "", none⟩, words := "section 126 of the States Reorganisation Act, 1956 (37 of 1956)", evidence := .notAmong "126" "The States Reorganisation Act, 1956 (IND_central_1680)" IndianLaw.Central.Idx.Act1680.index 0 1, note := "Cites non-existent section 126 of The States Reorganisation Act, 1956 (complete Act with 127 sections, max 130)." }
/-- /in/central/IND_central_16823/s56: Intra-Act citation "section 193" points to non-existent s.193 (complete Act with 148 sections, max 164). -/
noncomputable def f_10880e35d3d5 : Fault := { id := "10880e35d3d5", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16823.S0.«s56», "", none⟩, words := "section 193", evidence := .notAmong "193" "IND_central_16823 (IND_central_16823)" IndianLaw.Central.Idx.Act16823.index 0 1, note := "Intra-Act citation \"section 193\" points to non-existent s.193 (complete Act with 148 sections, max 164)." }
/-- /in/central/IND_central_16823/s50: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 148 sections, max 164). -/
noncomputable def f_fafd45da8dc7 : Fault := { id := "fafd45da8dc7", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16823.S0.«s50», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_16823 (IND_central_16823)" IndianLaw.Central.Idx.Act16823.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 148 sections, max 164)." }
/-- /in/central/IND_central_16823/s95: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 148 sections, max 164). -/
noncomputable def f_ad6b97cb5ee7 : Fault := { id := "ad6b97cb5ee7", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16823.S0.«s95», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_16823 (IND_central_16823)" IndianLaw.Central.Idx.Act16823.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 148 sections, max 164)." }
/-- /in/central/IND_central_16823/s56: Intra-Act citation "section 228" points to non-existent s.228 (complete Act with 148 sections, max 164). -/
noncomputable def f_371df3d3ab0b : Fault := { id := "371df3d3ab0b", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16823.S0.«s56», "", none⟩, words := "section 228", evidence := .notAmong "228" "IND_central_16823 (IND_central_16823)" IndianLaw.Central.Idx.Act16823.index 0 1, note := "Intra-Act citation \"section 228\" points to non-existent s.228 (complete Act with 148 sections, max 164)." }
/-- /in/central/IND_central_16901/s4: Intra-Act citation "section 183" points to non-existent s.183 (complete Act with 35 sections, max 35). -/
noncomputable def f_ddbbfeec143b : Fault := { id := "ddbbfeec143b", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16901.S0.«s4», "", none⟩, words := "section 183", evidence := .notAmong "183" "IND_central_16901 (IND_central_16901)" IndianLaw.Central.Idx.Act16901.index 0 1, note := "Intra-Act citation \"section 183\" points to non-existent s.183 (complete Act with 35 sections, max 35)." }
/-- /in/central/IND_central_16901/s4: Intra-Act citation "section 184" points to non-existent s.184 (complete Act with 35 sections, max 35). -/
noncomputable def f_2980a4866c80 : Fault := { id := "2980a4866c80", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16901.S0.«s4», "", none⟩, words := "section 184", evidence := .notAmong "184" "IND_central_16901 (IND_central_16901)" IndianLaw.Central.Idx.Act16901.index 0 1, note := "Intra-Act citation \"section 184\" points to non-existent s.184 (complete Act with 35 sections, max 35)." }
/-- /in/central/IND_central_16956/s58: Intra-Act citation "section 193" points to non-existent s.193 (complete Act with 77 sections, max 76). -/
noncomputable def f_e5b2a1364307 : Fault := { id := "e5b2a1364307", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16956.S0.«s58», "", none⟩, words := "section 193", evidence := .notAmong "193" "IND_central_16956 (IND_central_16956)" IndianLaw.Central.Idx.Act16956.index 0 1, note := "Intra-Act citation \"section 193\" points to non-existent s.193 (complete Act with 77 sections, max 76)." }
/-- /in/central/IND_central_16956/s58: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 77 sections, max 76). -/
noncomputable def f_119fa6a7e633 : Fault := { id := "119fa6a7e633", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act16956.S0.«s58», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_16956 (IND_central_16956)" IndianLaw.Central.Idx.Act16956.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 77 sections, max 76)." }
/-- /in/central/IND_central_17046/s50: Intra-Act citation "section 28" points to non-existent s.28 (complete Act with 53 sections, max 54). -/
noncomputable def f_16cd976682d1 : Fault := { id := "16cd976682d1", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act17046.S0.«s50», "", none⟩, words := "section 28", evidence := .notAmong "28" "IND_central_17046 (IND_central_17046)" IndianLaw.Central.Idx.Act17046.index 0 1, note := "Intra-Act citation \"section 28\" points to non-existent s.28 (complete Act with 53 sections, max 54)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 11" points to non-existent s.11 (complete Act with 7 sections, max 6). -/
noncomputable def f_0a969f81d74e : Fault := { id := "0a969f81d74e", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 11", evidence := .notAmong "11" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 11\" points to non-existent s.11 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 114" points to non-existent s.114 (complete Act with 7 sections, max 6). -/
noncomputable def f_8be52a986952 : Fault := { id := "8be52a986952", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 114", evidence := .notAmong "114" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 114\" points to non-existent s.114 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 137" points to non-existent s.137 (complete Act with 7 sections, max 6). -/
noncomputable def f_c919e79582ce : Fault := { id := "c919e79582ce", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 137", evidence := .notAmong "137" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 137\" points to non-existent s.137 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 15" points to non-existent s.15 (complete Act with 7 sections, max 6). -/
noncomputable def f_ad76fe1fc89e : Fault := { id := "ad76fe1fc89e", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 15", evidence := .notAmong "15" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 15\" points to non-existent s.15 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 23" points to non-existent s.23 (complete Act with 7 sections, max 6). -/
noncomputable def f_84ff3576324d : Fault := { id := "84ff3576324d", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 23", evidence := .notAmong "23" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 23\" points to non-existent s.23 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "section 26" points to non-existent s.26 (complete Act with 7 sections, max 6). -/
noncomputable def f_238233fd9301 : Fault := { id := "238233fd9301", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "section 26", evidence := .notAmong "26" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"section 26\" points to non-existent s.26 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 558" points to non-existent s.558 (complete Act with 7 sections, max 6). -/
noncomputable def f_b87cd81e42d1 : Fault := { id := "b87cd81e42d1", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 558", evidence := .notAmong "558" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 558\" points to non-existent s.558 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 565" points to non-existent s.565 (complete Act with 7 sections, max 6). -/
noncomputable def f_d60697297de0 : Fault := { id := "d60697297de0", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 565", evidence := .notAmong "565" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 565\" points to non-existent s.565 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 582" points to non-existent s.582 (complete Act with 7 sections, max 6). -/
noncomputable def f_8852051f479a : Fault := { id := "8852051f479a", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 582", evidence := .notAmong "582" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 582\" points to non-existent s.582 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 5A" points to non-existent s.5A (complete Act with 7 sections, max 6). -/
noncomputable def f_5213d7d0a549 : Fault := { id := "5213d7d0a549", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 5A", evidence := .notAmong "5A" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 0 1, note := "Intra-Act citation \"Section 5A\" points to non-existent s.5A (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1722/s6: Intra-Act citation "Section 80" points to non-existent s.80 (complete Act with 7 sections, max 6). -/
noncomputable def f_d3f88e25418f : Fault := { id := "d3f88e25418f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1722.S0.«s6», "", none⟩, words := "Section 80", evidence := .notAmong "80" "IND_central_1722 (IND_central_1722)" IndianLaw.Central.Idx.Act1722.index 1 0, note := "Intra-Act citation \"Section 80\" points to non-existent s.80 (complete Act with 7 sections, max 6)." }
/-- /in/central/IND_central_1738/s13: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 31 sections, max 31). -/
noncomputable def f_14cfbe3851d0 : Fault := { id := "14cfbe3851d0", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1738.S0.«s13», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_1738 (IND_central_1738)" IndianLaw.Central.Idx.Act1738.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 31 sections, max 31)." }
/-- /in/central/IND_central_1742/s47: Intra-Act citation "section 290" points to non-existent s.290 (complete Act with 149 sections, max 152). -/
noncomputable def f_e226cf176bb7 : Fault := { id := "e226cf176bb7", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1742.S0.«s47», "", none⟩, words := "section 290", evidence := .notAmong "290" "IND_central_1742 (IND_central_1742)" IndianLaw.Central.Idx.Act1742.index 0 1, note := "Intra-Act citation \"section 290\" points to non-existent s.290 (complete Act with 149 sections, max 152)." }
/-- /in/central/IND_central_1754/s39: Intra-Act citation "sub-section (1) of section 19" points to non-existent s.19 (complete Act with 54 sections, max 40). -/
noncomputable def f_399c635e760d : Fault := { id := "399c635e760d", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1754.S0.«s39», "", none⟩, words := "sub-section (1) of section 19", evidence := .notAmong "19" "IND_central_1754 (IND_central_1754)" IndianLaw.Central.Idx.Act1754.index 0 1, note := "Intra-Act citation \"sub-section (1) of section 19\" points to non-existent s.19 (complete Act with 54 sections, max 40)." }
/-- /in/central/IND_central_1754/s39: Intra-Act citation "sub-section (4) of section 19" points to non-existent s.19 (complete Act with 54 sections, max 40). -/
noncomputable def f_cdf3c5a62a3c : Fault := { id := "cdf3c5a62a3c", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1754.S0.«s39», "", none⟩, words := "sub-section (4) of section 19", evidence := .notAmong "19" "IND_central_1754 (IND_central_1754)" IndianLaw.Central.Idx.Act1754.index 0 1, note := "Intra-Act citation \"sub-section (4) of section 19\" points to non-existent s.19 (complete Act with 54 sections, max 40)." }
/-- /in/central/IND_central_1754/s39: Intra-Act citation "section 20A" points to non-existent s.20A (complete Act with 54 sections, max 40). -/
noncomputable def f_fa8db4db2508 : Fault := { id := "fa8db4db2508", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1754.S0.«s39», "", none⟩, words := "section 20A", evidence := .notAmong "20A" "IND_central_1754 (IND_central_1754)" IndianLaw.Central.Idx.Act1754.index 0 1, note := "Intra-Act citation \"section 20A\" points to non-existent s.20A (complete Act with 54 sections, max 40)." }
/-- /in/central/IND_central_1754/s39: Intra-Act citation "section 20B" points to non-existent s.20B (complete Act with 54 sections, max 40). -/
noncomputable def f_30288ea9999f : Fault := { id := "30288ea9999f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1754.S0.«s39», "", none⟩, words := "section 20B", evidence := .notAmong "20B" "IND_central_1754 (IND_central_1754)" IndianLaw.Central.Idx.Act1754.index 0 1, note := "Intra-Act citation \"section 20B\" points to non-existent s.20B (complete Act with 54 sections, max 40)." }

theorem ok0 : [f_75e218348802, f_a6be8b060e4f, f_cd90f48d662f, f_8c5f3916f20d, f_e24034f53ffb, f_10880e35d3d5, f_fafd45da8dc7, f_ad6b97cb5ee7, f_371df3d3ab0b, f_ddbbfeec143b].all Fault.ok = true := by decide +kernel
theorem ok1 : [f_2980a4866c80, f_e5b2a1364307, f_119fa6a7e633, f_16cd976682d1, f_0a969f81d74e, f_8be52a986952, f_c919e79582ce, f_ad76fe1fc89e, f_84ff3576324d, f_238233fd9301].all Fault.ok = true := by decide +kernel
theorem ok2 : [f_b87cd81e42d1, f_d60697297de0, f_8852051f479a, f_5213d7d0a549, f_d3f88e25418f, f_14cfbe3851d0, f_e226cf176bb7, f_399c635e760d, f_cdf3c5a62a3c, f_fa8db4db2508].all Fault.ok = true := by decide +kernel
theorem ok3 : [f_30288ea9999f].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_75e218348802, f_a6be8b060e4f, f_cd90f48d662f, f_8c5f3916f20d, f_e24034f53ffb, f_10880e35d3d5, f_fafd45da8dc7, f_ad6b97cb5ee7, f_371df3d3ab0b, f_ddbbfeec143b, f_2980a4866c80, f_e5b2a1364307, f_119fa6a7e633, f_16cd976682d1, f_0a969f81d74e, f_8be52a986952, f_c919e79582ce, f_ad76fe1fc89e, f_84ff3576324d, f_238233fd9301, f_b87cd81e42d1, f_d60697297de0, f_8852051f479a, f_5213d7d0a549, f_d3f88e25418f, f_14cfbe3851d0, f_e226cf176bb7, f_399c635e760d, f_cdf3c5a62a3c, f_fa8db4db2508, f_30288ea9999f]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_75e218348802, f_a6be8b060e4f, f_cd90f48d662f, f_8c5f3916f20d, f_e24034f53ffb, f_10880e35d3d5, f_fafd45da8dc7, f_ad6b97cb5ee7, f_371df3d3ab0b, f_ddbbfeec143b, f_2980a4866c80, f_e5b2a1364307, f_119fa6a7e633, f_16cd976682d1, f_0a969f81d74e, f_8be52a986952, f_c919e79582ce, f_ad76fe1fc89e, f_84ff3576324d, f_238233fd9301, f_b87cd81e42d1, f_d60697297de0, f_8852051f479a, f_5213d7d0a549, f_d3f88e25418f, f_14cfbe3851d0, f_e226cf176bb7, f_399c635e760d, f_cdf3c5a62a3c, f_fa8db4db2508, f_30288ea9999f].all (fun f => f.evidence.proves) = true := by decide +kernel

end IndianLaw.Faults.Central.DanglingRef.F20
