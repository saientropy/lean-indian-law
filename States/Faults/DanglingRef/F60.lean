import IndianLaw.Kernel.Fault
import IndianLaw.Central.Idx.Act1421.Index
import IndianLaw.Central.Idx.Act1547.Index
import IndianLaw.Central.Idx.Act1631.Index
import IndianLaw.Central.Idx.Act1663.Index
import IndianLaw.Central.Idx.Act1680.Index
import IndianLaw.Central.Idx.Act19226.Index
import IndianLaw.Central.Idx.Act2294.Index
import IndianLaw.Central.Idx.Act2317.Index
import States.AN.S0
import States.AN.S1
import States.AP.S3
import States.AR.Idx.I0
import States.CH.S12
import States.GJ.S1
import States.HP.S5
import States.KA.Idx.I1
import States.MH.Idx.I9
import States.MH.S2
import States.PB.S2
import States.PY.S2
import States.TG.S1
import States.TN.S0
import States.TR.S5
import States.UP.S5
import States.WB.S6

/-! Fault proof shard `States.Faults.DanglingRef.F60` (17 `danglingRef` fault(s)). -/

namespace States.Faults.DanglingRef.F60
open IndianLaw

/-- /in/state/maharashtra/IND_state_15842/s3: Cites non-existent section 9B of The Mines and Minerals (Development and Regulation) Act, 1957 (complete Act with 20 sections, max 21). -/
noncomputable def f_94d03be7102b : Fault := { id := "94d03be7102b", kind := .danglingRef, site := ⟨States.MH.S2.IND_state_15842_s_3, "", none⟩, words := "sub-section (1) of section 9B of the Mines and Minerals (Development and Regulation) Act, 1957 (67 of 1957)", evidence := .notAmong "9B" "The Mines and Minerals (Development and Regulation) Act, 1957 (IND_central_1421)" IndianLaw.Central.Idx.Act1421.index 0 1, note := "Cites non-existent section 9B of The Mines and Minerals (Development and Regulation) Act, 1957 (complete Act with 20 sections, max 21)." }
/-- /in/state/maharashtra/IND_state_20371/s73: Cites non-existent section 11 of The Prevention of Cruelty to Animals Act, 1960 (complete Act with 41 sections, max 41). -/
noncomputable def f_5871d2cac3f0 : Fault := { id := "5871d2cac3f0", kind := .danglingRef, site := ⟨States.MH.Idx.IND_state_20371.s_73, "", none⟩, words := "sub-section (1) of section 11 of the Prevention of Cruelty to Animals Act, 1960 (59 of 1960)", evidence := .notAmong "11" "The Prevention of Cruelty to Animals Act, 1960 (IND_central_1547)" IndianLaw.Central.Idx.Act1547.index 0 1, note := "Cites non-existent section 11 of The Prevention of Cruelty to Animals Act, 1960 (complete Act with 41 sections, max 41)." }
/-- /in/state/west-bengal/IND_state_14362/s3: Cites non-existent section 46 of The Advocates Act, 1961 (complete Act with 80 sections, max 60). -/
noncomputable def f_8c4f25cdcf17 : Fault := { id := "8c4f25cdcf17", kind := .danglingRef, site := ⟨States.WB.S6.IND_state_14362_s_3, "", none⟩, words := "section 46 of the Advocates Act, 1961", evidence := .notAmong "46" "The Advocates Act, 1961 (IND_central_1631)" IndianLaw.Central.Idx.Act1631.index 0 1, note := "Cites non-existent section 46 of The Advocates Act, 1961 (complete Act with 80 sections, max 60)." }
/-- /in/state/arunachal-pradesh/IND_state_11958/s63: Cites non-existent section 135A of The Representation of the People Act, 1950 (complete Act with 45 sections, max 32). -/
noncomputable def f_98613f4a71cb : Fault := { id := "98613f4a71cb", kind := .danglingRef, site := ⟨States.AR.Idx.IND_state_11958.s_63, "", none⟩, words := "section 135A of the Representation of the People Act, 1950", evidence := .notAmong "135A" "The Representation of the People Act, 1950 (IND_central_1663)" IndianLaw.Central.Idx.Act1663.index 0 1, note := "Cites non-existent section 135A of The Representation of the People Act, 1950 (complete Act with 45 sections, max 32)." }
/-- /in/state/uttar-pradesh/IND_state_20320/s3: Cites non-existent section 126 of The States Reorganisation Act, 1956 (complete Act with 127 sections, max 130). -/
noncomputable def f_bab10a85f38d : Fault := { id := "bab10a85f38d", kind := .danglingRef, site := ⟨States.UP.S5.IND_state_20320_s_3, "", none⟩, words := "section 126 of the States Reorganisation Act, 1956 (37 of 1956)", evidence := .notAmong "126" "The States Reorganisation Act, 1956 (IND_central_1680)" IndianLaw.Central.Idx.Act1680.index 0 1, note := "Cites non-existent section 126 of The States Reorganisation Act, 1956 (complete Act with 127 sections, max 130)." }
/-- /in/state/gujarat/IND_state_4387/s9: Cites non-existent section 157 of The Co-operative Societies Act, 1912 (complete Act with 50 sections, max 50). -/
noncomputable def f_caf120670e93 : Fault := { id := "caf120670e93", kind := .danglingRef, site := ⟨States.GJ.S1.IND_state_4387_s_9, "", none⟩, words := "section 157 of the Co-operative Societies Act", evidence := .notAmong "157" "The Co-operative Societies Act, 1912 (IND_central_19226)" IndianLaw.Central.Idx.Act19226.index 0 1, note := "Cites non-existent section 157 of The Co-operative Societies Act, 1912 (complete Act with 50 sections, max 50)." }
/-- /in/state/puducherry/IND_state_8382/s5: Cites non-existent section 83 of The Co-operative Societies Act, 1912 (complete Act with 50 sections, max 50). -/
noncomputable def f_50658e2ba33d : Fault := { id := "50658e2ba33d", kind := .danglingRef, site := ⟨States.PY.S2.IND_state_8382_s_5, "", none⟩, words := "sub-section (1) of section 83 of the Co-operative Societies Act", evidence := .notAmong "83" "The Co-operative Societies Act, 1912 (IND_central_19226)" IndianLaw.Central.Idx.Act19226.index 0 1, note := "Cites non-existent section 83 of The Co-operative Societies Act, 1912 (complete Act with 50 sections, max 50)." }
/-- /in/state/andaman-nicobar/IND_state_19313/s70: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_4cb78d520f75 : Fault := { id := "4cb78d520f75", kind := .danglingRef, site := ⟨States.AN.S1.IND_state_19313_s_70, "", none⟩, words := "section 11 of the Cattle-trespass Act, 1871 (1 of 1871)", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/andhra-pradesh/IND_state_16404/s61: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_2ea50e686690 : Fault := { id := "2ea50e686690", kind := .danglingRef, site := ⟨States.AP.S3.IND_state_16404_s_61, "", none⟩, words := "section 11 of the Cattle Trespass Act 1871", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/himachal-pradesh/IND_state_5683/s66: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_fc2a4ca8ffb2 : Fault := { id := "fc2a4ca8ffb2", kind := .danglingRef, site := ⟨States.HP.S5.IND_state_5683_s_66, "", none⟩, words := "section 11 of the Cattle Trespass Act, 1871 (1 of 1871)", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/karnataka/IND_state_7005/s60: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_bf06266645e6 : Fault := { id := "bf06266645e6", kind := .danglingRef, site := ⟨States.KA.Idx.IND_state_7005.s_60, "", none⟩, words := "section 11 of the Cattle Trespass Act, 1871", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/telangana/IND_state_8077/s61: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_e8439a697fea : Fault := { id := "e8439a697fea", kind := .danglingRef, site := ⟨States.TG.S1.IND_state_8077_s_61, "", none⟩, words := "section 11 of the Cattle Trespass Act, 1871", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/tamil-nadu/IND_state_13114/s70: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_45b2261845cf : Fault := { id := "45b2261845cf", kind := .danglingRef, site := ⟨States.TN.S0.IND_state_13114_s_70, "", none⟩, words := "section 11 of the Cattle-trespass Act, 1871 (1 of 1871)", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/tripura/IND_state_19376/s70: Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31). -/
noncomputable def f_a10fefa74d8f : Fault := { id := "a10fefa74d8f", kind := .danglingRef, site := ⟨States.TR.S5.IND_state_19376_s_70, "", none⟩, words := "section 11 of the Cattle-trespass Act, 1871 (1 of 1871)", evidence := .notAmong "11" "The Cattle-Trespass Act, 1871 (IND_central_2294)" IndianLaw.Central.Idx.Act2294.index 0 1, note := "Cites non-existent section 11 of The Cattle-Trespass Act, 1871 (complete Act with 29 sections, max 31)." }
/-- /in/state/andaman-nicobar/IND_state_18982/s42: Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15). -/
noncomputable def f_cb8a7d03b887 : Fault := { id := "cb8a7d03b887", kind := .danglingRef, site := ⟨States.AN.S0.IND_state_18982_s_42, "", none⟩, words := "section 20 of the Charitable Endowments Act, 1890", evidence := .notAmong "20" "The Charitable Endowments Act, 1890 (IND_central_2317)" IndianLaw.Central.Idx.Act2317.index 0 1, note := "Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15)." }
/-- /in/state/chandigarh/IND_state_7775/s43: Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15). -/
noncomputable def f_bda3b55ef61a : Fault := { id := "bda3b55ef61a", kind := .danglingRef, site := ⟨States.CH.S12.IND_state_7775_s_43, "", none⟩, words := "section 20 of the Charitable Endowments Act, 1890", evidence := .notAmong "20" "The Charitable Endowments Act, 1890 (IND_central_2317)" IndianLaw.Central.Idx.Act2317.index 0 1, note := "Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15)." }
/-- /in/state/punjab/IND_state_19053/s43: Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15). -/
noncomputable def f_eaa9d6b61fe0 : Fault := { id := "eaa9d6b61fe0", kind := .danglingRef, site := ⟨States.PB.S2.IND_state_19053_s_43, "", none⟩, words := "section 20 of the Charitable Endowments Act, 1890", evidence := .notAmong "20" "The Charitable Endowments Act, 1890 (IND_central_2317)" IndianLaw.Central.Idx.Act2317.index 0 1, note := "Cites non-existent section 20 of The Charitable Endowments Act, 1890 (complete Act with 14 sections, max 15)." }

theorem ok0 : [f_94d03be7102b, f_5871d2cac3f0, f_8c4f25cdcf17, f_98613f4a71cb, f_bab10a85f38d, f_caf120670e93, f_50658e2ba33d, f_4cb78d520f75, f_2ea50e686690, f_fc2a4ca8ffb2].all Fault.ok = true := by decide +kernel
theorem ok1 : [f_bf06266645e6, f_e8439a697fea, f_45b2261845cf, f_a10fefa74d8f, f_cb8a7d03b887, f_bda3b55ef61a, f_eaa9d6b61fe0].all Fault.ok = true := by decide +kernel
noncomputable def all : List Fault := [f_94d03be7102b, f_5871d2cac3f0, f_8c4f25cdcf17, f_98613f4a71cb, f_bab10a85f38d, f_caf120670e93, f_50658e2ba33d, f_4cb78d520f75, f_2ea50e686690, f_fc2a4ca8ffb2, f_bf06266645e6, f_e8439a697fea, f_45b2261845cf, f_a10fefa74d8f, f_cb8a7d03b887, f_bda3b55ef61a, f_eaa9d6b61fe0]
theorem current : all.all (fun f => f.kind.current) = true := by decide +kernel
theorem proved : [f_94d03be7102b, f_5871d2cac3f0, f_8c4f25cdcf17, f_98613f4a71cb, f_bab10a85f38d, f_caf120670e93, f_50658e2ba33d, f_4cb78d520f75, f_2ea50e686690, f_fc2a4ca8ffb2, f_bf06266645e6, f_e8439a697fea, f_45b2261845cf, f_a10fefa74d8f, f_cb8a7d03b887, f_bda3b55ef61a, f_eaa9d6b61fe0].all (fun f => f.evidence.proves) = true := by decide +kernel

end States.Faults.DanglingRef.F60
