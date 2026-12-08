import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.Act1644.S0
import IndianLaw.Central.Idx.Act1881.S0
import IndianLaw.Central.Idx.Act1955.S0
import IndianLaw.Central.Idx.Copyright1957.S0
import IndianLaw.Central.Idx.ItAct2000.Index
import IndianLaw.Central.Idx.MotorVehicles1988.Index
import IndianLaw.Central.Idx.MotorVehicles1988.S0
import IndianLaw.Central.Idx.Patents1970.Index
import IndianLaw.Central.Idx.Patents1970.S0
import IndianLaw.Central.Idx.Rbi1934.Index
import IndianLaw.Central.Idx.Rbi1934.S0
import IndianLaw.Central.Idx.Sebi1992.Index
import IndianLaw.Central.Idx.Sebi1992.S0
import IndianLaw.Central.Idx.TradeMarks1999.Index
import IndianLaw.Central.S53
import IndianLaw.Central.S56

/-! Fault proof shard `IndianLaw.Faults.Central.DanglingRef.F28` (12 `danglingRef` fault(s)). -/

namespace IndianLaw.Faults.Central.DanglingRef.F28
open IndianLaw

/-- /in/central/IND_central_2160/s37: Cites non-existent section 43 of The Information Technology Act, 2000 (complete Act with 104 sections, max 92). -/
noncomputable def f_d991c27a6ba5 : Fault := { id := "d991c27a6ba5", kind := .danglingRef, site := ⟨IndianLaw.Central.S56.«IND_central_2160__s37», "", none⟩, words := "section 43 of the Information Technology Act, 2000 (21 of 2000)", evidence := .notAmong "43" "The Information Technology Act, 2000 (IND_central_1999)" IndianLaw.Central.Idx.ItAct2000.index 0 1, note := "Cites non-existent section 43 of The Information Technology Act, 2000 (complete Act with 104 sections, max 92)." }
/-- /in/central/IND_central_1798/s27: Intra-Act citation "sub-section (2) of section 2A" points to non-existent s.2A (complete Act with 217 sections, max 217). -/
noncomputable def f_211db4900649 : Fault := { id := "211db4900649", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.MotorVehicles1988.S0.«s27», "", none⟩, words := "sub-section (2) of section 2A", evidence := .notAmong "2A" "IND_central_1798 (IND_central_1798)" IndianLaw.Central.Idx.MotorVehicles1988.index 0 1, note := "Intra-Act citation \"sub-section (2) of section 2A\" points to non-existent s.2A (complete Act with 217 sections, max 217)." }
/-- /in/central/IND_central_1392/s7: Intra-Act citation "Section 71A" points to non-existent s.71A (complete Act with 147 sections, max 162). -/
noncomputable def f_20c1ee97b69e : Fault := { id := "20c1ee97b69e", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Patents1970.S0.«s7», "", none⟩, words := "Section 71A", evidence := .notAmong "71A" "IND_central_1392 (IND_central_1392)" IndianLaw.Central.Idx.Patents1970.index 0 1, note := "Intra-Act citation \"Section 71A\" points to non-existent s.71A (complete Act with 147 sections, max 162)." }
/-- /in/central/IND_central_1881/s28: Cites non-existent section 451 of The Reserve Bank of India Act, 1934 (complete Act with 115 sections, max 61). -/
noncomputable def f_c3168d5bcd1f : Fault := { id := "c3168d5bcd1f", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1881.S0.«s28», "", none⟩, words := "section 451 of the Reserve Bank of India Act, 1934 (2 of 1934)", evidence := .notAmong "451" "The Reserve Bank of India Act, 1934 (IND_central_2398)" IndianLaw.Central.Idx.Rbi1934.index 0 1, note := "Cites non-existent section 451 of The Reserve Bank of India Act, 1934 (complete Act with 115 sections, max 61)." }
/-- /in/central/IND_central_2398/s45NA: Intra-Act citation "section 133" points to non-existent s.133 (complete Act with 115 sections, max 61). -/
noncomputable def f_9f74d6e6efca : Fault := { id := "9f74d6e6efca", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Rbi1934.S0.«s45NA», "", none⟩, words := "section 133", evidence := .notAmong "133" "IND_central_2398 (IND_central_2398)" IndianLaw.Central.Idx.Rbi1934.index 0 1, note := "Intra-Act citation \"section 133\" points to non-existent s.133 (complete Act with 115 sections, max 61)." }
/-- /in/central/IND_central_2398/s58: Intra-Act citation "sub-section (12) of section 45ZI" points to non-existent s.45ZI (complete Act with 115 sections, max 61). -/
noncomputable def f_c0039ce89181 : Fault := { id := "c0039ce89181", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Rbi1934.S0.«s58», "", none⟩, words := "sub-section (12) of section 45ZI", evidence := .notAmong "45ZI" "IND_central_2398 (IND_central_2398)" IndianLaw.Central.Idx.Rbi1934.index 0 1, note := "Intra-Act citation \"sub-section (12) of section 45ZI\" points to non-existent s.45ZI (complete Act with 115 sections, max 61)." }
/-- /in/central/IND_central_1644/s2: Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35). -/
noncomputable def f_95d1c1f0ab76 : Fault := { id := "95d1c1f0ab76", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1644.S0.«s2», "", none⟩, words := "sub-section (1) of section 15K of the Securities and Exchange Board of India Act, 1992 (15 of 1992)", evidence := .notAmong "15K" "The Securities and Exchange Board of India Act, 1992 (IND_central_1890)" IndianLaw.Central.Idx.Sebi1992.index 0 1, note := "Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35)." }
/-- /in/central/IND_central_1955/s2: Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35). -/
noncomputable def f_b795a3c9c486 : Fault := { id := "b795a3c9c486", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Act1955.S0.«s2», "", none⟩, words := "sub-section (1) of section 15K of the Securities and Exchange Board of India Act, 1992 (15 of 1992)", evidence := .notAmong "15K" "The Securities and Exchange Board of India Act, 1992 (IND_central_1890)" IndianLaw.Central.Idx.Sebi1992.index 0 1, note := "Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35)." }
/-- /in/central/IND_central_1890/s15U: Intra-Act citation "section 195" points to non-existent s.195 (complete Act with 66 sections, max 35). -/
noncomputable def f_fe4bc15d91a8 : Fault := { id := "fe4bc15d91a8", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Sebi1992.S0.«s15U», "", none⟩, words := "section 195", evidence := .notAmong "195" "IND_central_1890 (IND_central_1890)" IndianLaw.Central.Idx.Sebi1992.index 0 1, note := "Intra-Act citation \"section 195\" points to non-existent s.195 (complete Act with 66 sections, max 35)." }
/-- /in/central/IND_central_1890/s15U: Intra-Act citation "section 196" points to non-existent s.196 (complete Act with 66 sections, max 35). -/
noncomputable def f_e40393fa8cab : Fault := { id := "e40393fa8cab", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Sebi1992.S0.«s15U», "", none⟩, words := "section 196", evidence := .notAmong "196" "IND_central_1890 (IND_central_1890)" IndianLaw.Central.Idx.Sebi1992.index 0 1, note := "Intra-Act citation \"section 196\" points to non-existent s.196 (complete Act with 66 sections, max 35)." }
/-- /in/central/IND_central_2117/s1: Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35). -/
noncomputable def f_4a6b5a33f6e4 : Fault := { id := "4a6b5a33f6e4", kind := .danglingRef, site := ⟨IndianLaw.Central.S53.«IND_central_2117__s1», "", none⟩, words := "subsection (1) of section 15K of the Securities and Exchange Board of India Act, 1992(15 of 1992)", evidence := .notAmong "15K" "The Securities and Exchange Board of India Act, 1992 (IND_central_1890)" IndianLaw.Central.Idx.Sebi1992.index 0 1, note := "Cites non-existent section 15K of The Securities and Exchange Board of India Act, 1992 (complete Act with 66 sections, max 35)." }
/-- /in/central/IND_central_1367/s10: Cites non-existent section 83 of The Trade Marks Act, 1999 (complete Act with 161 sections, max 159). -/
noncomputable def f_eb9dfa9421b5 : Fault := { id := "eb9dfa9421b5", kind := .danglingRef, site := ⟨IndianLaw.Central.Idx.Copyright1957.S0.«s10», "", none⟩, words := "section 83 of the Trade Marks Act, 1999 (47 of 1999)", evidence := .notAmong "83" "The Trade Marks Act, 1999 (IND_central_1993)" IndianLaw.Central.Idx.TradeMarks1999.index 0 1, note := "Cites non-existent section 83 of The Trade Marks Act, 1999 (complete Act with 161 sections, max 159)." }

theorem ok0 : [f_d991c27a6ba5, f_211db4900649, f_20c1ee97b69e, f_c3168d5bcd1f, f_9f74d6e6efca, f_c0039ce89181, f_95d1c1f0ab76, f_b795a3c9c486, f_fe4bc15d91a8, f_e40393fa8cab].all Fault.ok = true := by decide +kernel
theorem ok1 : [f_4a6b5a33f6e4, f_eb9dfa9421b5].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_d991c27a6ba5, f_211db4900649, f_20c1ee97b69e, f_c3168d5bcd1f, f_9f74d6e6efca, f_c0039ce89181, f_95d1c1f0ab76, f_b795a3c9c486, f_fe4bc15d91a8, f_e40393fa8cab, f_4a6b5a33f6e4, f_eb9dfa9421b5]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_d991c27a6ba5, f_211db4900649, f_20c1ee97b69e, f_c3168d5bcd1f, f_9f74d6e6efca, f_c0039ce89181, f_95d1c1f0ab76, f_b795a3c9c486, f_fe4bc15d91a8, f_e40393fa8cab, f_4a6b5a33f6e4, f_eb9dfa9421b5].all (fun f => f.evidence.proves) = true := by decide +kernel

end IndianLaw.Faults.Central.DanglingRef.F28
