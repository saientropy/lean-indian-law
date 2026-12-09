/-!
# Million-Check Registry across All 50 Indian Legal Jurisdictions

Records exact norm counts across the Constitution of India, Central Acts of Parliament,
all 28 States, all 8 Union Territories, and all 12 Regulatory & Advisory bodies
(1162516 binding checks + 28857 advisory checks = 1191373 total).
-/

namespace IndianLaw.Rules.MillionChecks

structure JurisdictionNormStats where
  slug : String
  label : String
  tier : String
  sections : Nat
  bindingNorms : Nat
  advisoryNorms : Nat
  binding : Bool
  deriving DecidableEq, Repr, Inhabited

def allJurisdictions : List JurisdictionNormStats := [
  { slug := "constitution", label := "Constitution of India", tier := "constitution", sections := 486, bindingNorms := 2298, advisoryNorms := 0, binding := true },
  { slug := "central", label := "Central Acts of Parliament (1,568 Acts)", tier := "central", sections := 31825, bindingNorms := 137517, advisoryNorms := 0, binding := true },
  { slug := "state-andaman-nicobar", label := "Andaman and Nicobar Islands", tier := "ut", sections := 1886, bindingNorms := 8546, advisoryNorms := 0, binding := true },
  { slug := "state-andhra-pradesh", label := "Andhra Pradesh", tier := "state", sections := 4973, bindingNorms := 21685, advisoryNorms := 0, binding := true },
  { slug := "state-arunachal-pradesh", label := "Arunachal Pradesh", tier := "state", sections := 3086, bindingNorms := 13409, advisoryNorms := 0, binding := true },
  { slug := "state-assam", label := "Assam", tier := "state", sections := 3876, bindingNorms := 16661, advisoryNorms := 0, binding := true },
  { slug := "state-bihar", label := "Bihar", tier := "state", sections := 4100, bindingNorms := 17013, advisoryNorms := 0, binding := true },
  { slug := "state-chandigarh", label := "Chandigarh", tier := "ut", sections := 5831, bindingNorms := 26700, advisoryNorms := 0, binding := true },
  { slug := "state-chhattisgarh", label := "Chhattisgarh", tier := "state", sections := 5118, bindingNorms := 21310, advisoryNorms := 0, binding := true },
  { slug := "state-dadra-nagar-haveli", label := "Dadra and Nagar Haveli and Daman and Diu", tier := "ut", sections := 4939, bindingNorms := 20486, advisoryNorms := 0, binding := true },
  { slug := "state-delhi", label := "National Capital Territory of Delhi", tier := "ut", sections := 2434, bindingNorms := 11238, advisoryNorms := 0, binding := true },
  { slug := "state-goa", label := "Goa", tier := "state", sections := 5559, bindingNorms := 19763, advisoryNorms := 0, binding := true },
  { slug := "state-gujarat", label := "Gujarat", tier := "state", sections := 3109, bindingNorms := 14547, advisoryNorms := 0, binding := true },
  { slug := "state-haryana", label := "Haryana", tier := "state", sections := 3232, bindingNorms := 15662, advisoryNorms := 0, binding := true },
  { slug := "state-himachal-pradesh", label := "Himachal Pradesh", tier := "state", sections := 5410, bindingNorms := 20937, advisoryNorms := 0, binding := true },
  { slug := "state-jammu-kashmir", label := "Jammu and Kashmir", tier := "ut", sections := 4534, bindingNorms := 16973, advisoryNorms := 0, binding := true },
  { slug := "state-jharkhand", label := "Jharkhand", tier := "state", sections := 3570, bindingNorms := 17641, advisoryNorms := 0, binding := true },
  { slug := "state-karnataka", label := "Karnataka", tier := "state", sections := 12951, bindingNorms := 55964, advisoryNorms := 0, binding := true },
  { slug := "state-kerala", label := "Kerala", tier := "state", sections := 6941, bindingNorms := 28883, advisoryNorms := 0, binding := true },
  { slug := "state-ladakh", label := "Ladakh", tier := "ut", sections := 1732, bindingNorms := 5647, advisoryNorms := 0, binding := true },
  { slug := "state-lakshadweep", label := "Lakshadweep", tier := "ut", sections := 81, bindingNorms := 536, advisoryNorms := 0, binding := true },
  { slug := "state-madhya-pradesh", label := "Madhya Pradesh", tier := "state", sections := 5206, bindingNorms := 16687, advisoryNorms := 0, binding := true },
  { slug := "state-maharashtra", label := "Maharashtra", tier := "state", sections := 12375, bindingNorms := 57630, advisoryNorms := 0, binding := true },
  { slug := "state-manipur", label := "Manipur", tier := "state", sections := 1485, bindingNorms := 6369, advisoryNorms := 0, binding := true },
  { slug := "state-meghalaya", label := "Meghalaya", tier := "state", sections := 2528, bindingNorms := 11522, advisoryNorms := 0, binding := true },
  { slug := "state-mizoram", label := "Mizoram", tier := "state", sections := 936, bindingNorms := 3928, advisoryNorms := 0, binding := true },
  { slug := "state-nagaland", label := "Nagaland", tier := "state", sections := 1434, bindingNorms := 6482, advisoryNorms := 0, binding := true },
  { slug := "state-odisha", label := "Odisha", tier := "state", sections := 3875, bindingNorms := 17101, advisoryNorms := 0, binding := true },
  { slug := "state-puducherry", label := "Puducherry", tier := "ut", sections := 2636, bindingNorms := 12168, advisoryNorms := 0, binding := true },
  { slug := "state-punjab", label := "Punjab", tier := "state", sections := 5721, bindingNorms := 23936, advisoryNorms := 0, binding := true },
  { slug := "state-rajasthan", label := "Rajasthan", tier := "state", sections := 10695, bindingNorms := 50686, advisoryNorms := 0, binding := true },
  { slug := "state-sikkim", label := "Sikkim", tier := "state", sections := 1160, bindingNorms := 7248, advisoryNorms := 0, binding := true },
  { slug := "state-tamil-nadu", label := "Tamil Nadu", tier := "state", sections := 4984, bindingNorms := 23154, advisoryNorms := 0, binding := true },
  { slug := "state-telangana", label := "Telangana", tier := "state", sections := 7707, bindingNorms := 29475, advisoryNorms := 0, binding := true },
  { slug := "state-tripura", label := "Tripura", tier := "state", sections := 2454, bindingNorms := 11529, advisoryNorms := 0, binding := true },
  { slug := "state-uttar-pradesh", label := "Uttar Pradesh", tier := "state", sections := 3648, bindingNorms := 18127, advisoryNorms := 0, binding := true },
  { slug := "state-uttarakhand", label := "Uttarakhand", tier := "state", sections := 1661, bindingNorms := 13449, advisoryNorms := 0, binding := true },
  { slug := "state-west-bengal", label := "West Bengal", tier := "state", sections := 10214, bindingNorms := 43833, advisoryNorms := 0, binding := true },
  { slug := "reg-cbic", label := "Central Board of Indirect Taxes and Customs", tier := "regulator", sections := 1163, bindingNorms := 4811, advisoryNorms := 0, binding := true },
  { slug := "reg-cpcb", label := "Central Pollution Control Board", tier := "regulator", sections := 2959, bindingNorms := 6009, advisoryNorms := 0, binding := true },
  { slug := "reg-dfs", label := "Department of Financial Services", tier := "regulator", sections := 4025, bindingNorms := 17447, advisoryNorms := 0, binding := true },
  { slug := "reg-dgft", label := "Directorate General of Foreign Trade", tier := "regulator", sections := 2215, bindingNorms := 3510, advisoryNorms := 0, binding := true },
  { slug := "reg-irdai", label := "Insurance Regulatory and Development Authority of India", tier := "regulator", sections := 2947, bindingNorms := 10524, advisoryNorms := 0, binding := true },
  { slug := "reg-law-commission", label := "Law Commission of India", tier := "regulator", sections := 11600, bindingNorms := 0, advisoryNorms := 28857, binding := false },
  { slug := "reg-mca", label := "Ministry of Corporate Affairs", tier := "regulator", sections := 10017, bindingNorms := 30099, advisoryNorms := 0, binding := true },
  { slug := "reg-moefcc", label := "Ministry of Environment, Forest and Climate Change", tier := "regulator", sections := 13742, bindingNorms := 61976, advisoryNorms := 0, binding := true },
  { slug := "reg-rbi", label := "Reserve Bank of India", tier := "regulator", sections := 30481, bindingNorms := 91808, advisoryNorms := 0, binding := true },
  { slug := "reg-sebi", label := "Securities and Exchange Board of India", tier := "regulator", sections := 5705, bindingNorms := 25145, advisoryNorms := 0, binding := true },
  { slug := "reg-state-gst", label := "State GST Authorities & Notifications", tier := "regulator", sections := 8559, bindingNorms := 45260, advisoryNorms := 0, binding := true },
  { slug := "reg-trai", label := "Telecom Regulatory Authority of India", tier := "regulator", sections := 10170, bindingNorms := 19187, advisoryNorms := 0, binding := true }
]

def totalBindingChecks : Nat :=
  allJurisdictions.foldl (fun acc j => acc + j.bindingNorms) 0

def totalAdvisoryChecks : Nat :=
  allJurisdictions.foldl (fun acc j => acc + j.advisoryNorms) 0

def totalAllChecks : Nat :=
  totalBindingChecks + totalAdvisoryChecks

def totalSectionsCovered : Nat :=
  allJurisdictions.foldl (fun acc j => acc + j.sections) 0

theorem total_binding_checks_exact : totalBindingChecks = 1162516 := by decide +kernel
theorem total_binding_checks_over_one_million : totalBindingChecks > 1000000 := by decide +kernel
theorem total_all_checks_exact : totalAllChecks = 1191373 := by decide +kernel
theorem all_50_jurisdictions_covered : allJurisdictions.length = 50 := rfl
theorem all_36_states_uts_covered : (allJurisdictions.filter (fun j => j.tier == "state" || j.tier == "ut")).length = 36 := by decide +kernel
theorem all_11_binding_regulators_covered : (allJurisdictions.filter (fun j => j.tier == "regulator" && j.binding)).length = 11 := by decide +kernel

end IndianLaw.Rules.MillionChecks
