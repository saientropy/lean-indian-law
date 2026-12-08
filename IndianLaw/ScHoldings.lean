import IndianLaw.ScHoldings.Cases

/-!
# Verified Summary Theorems for Supreme Court of India Constitutional Holdings

Proves directly in Lean's kernel that every tracked struck-down provision remaining unamended in
official Indian bare texts (the Constitution of India, Central Acts, and State Acts) passes
`Fault.ok` with `Evidence.held`, establishing that the official bare text still prints the
invalidated provision as `.inForce`.
-/

namespace IndianLaw.ScHoldings
open IndianLaw

theorem allHoldings_length : allHoldings.length = 57 := by decide +kernel

theorem activeHeldFaults_length : activeHeldFaults.length = 34 := by decide +kernel

theorem activeHeldFaults_ok : activeHeldFaults.all Fault.ok = true := by
  simp only [activeHeldFaults, List.all_cons, List.all_nil, Bool.and_true, f_minerva_mills_1980_art368_4_ok, f_minerva_mills_1980_art368_5_ok, f_chandra_kumar_1997_art323a_2d_ok, f_chandra_kumar_1997_art323b_3d_ok, f_njac_2015_art124a_ok, f_njac_2015_art124b_ok, f_njac_2015_art124c_ok, f_kihoto_hollohan_1992_sch10_p7_ok, f_sambamurthy_1987_art371d_5_ok, f_kesavananda_minerva_art31c_ok, f_rajendra_shah_2021_part9b_ok, f_njac_2015_act_ok, f_madras_bar_2014_ntt_act_ok, f_sarbananda_sonowal_2005_imdt_act_ok, f_adr_2024_rbi_s31_3_ok, f_adr_2024_rpa_s29c_ok, f_adr_2024_companies_s182_ok, f_adr_2024_incometax_s13a_ok, f_lily_thomas_2013_rpa_s8_4_ok, f_pucl_2003_rpa_s33b_ok, f_subramanian_swamy_2014_dspe_s6a_ok, f_john_vallamattom_2003_succession_s118_ok, f_hiral_harsora_2016_dv_s2q_ok, f_hcc_2019_arbitration_s87_ok, f_shayara_bano_2017_shariat_s2_ok, f_madras_bar_2021_tribunals_s3_ok, f_shankarappa_2000_cinematograph_s6_ok, f_pramati_2014_rte_s12_ok, f_anwar_ali_sarkar_1952_wb_s5_ok, f_anuj_garg_2007_punjab_excise_s30_ok, f_ahar_2013_maharashtra_police_s33a_ok, f_pmk_2022_tn_vanniyar_act_ok, f_tn_v_kerala_2014_mullaperiyar_ok, f_anjum_kadari_2024_up_madarsa_ok]

theorem activeHeldFaults_kind : activeHeldFaults.all (fun f => f.kind == .heldUnconstitutional) = true := by
  decide +kernel

theorem activeHeldFaults_current : activeHeldFaults.all (fun f => f.kind.current) = true := by
  decide +kernel

theorem unamendedHoldings_count : (allHoldings.filter (·.stillPrintedUnamended)).length = 34 := by
  decide +kernel

theorem constUnamended_count : (allHoldings.filter (fun h => h.jurisdiction == .constitution && h.stillPrintedUnamended)).length = 11 := by
  decide +kernel

theorem centralUnamended_count : (allHoldings.filter (fun h => h.jurisdiction == .central && h.stillPrintedUnamended)).length = 17 := by
  decide +kernel

theorem stateUnamended_count :
    (allHoldings.filter (fun h => match h.jurisdiction with | .state _ => h.stillPrintedUnamended | _ => false)).length = 6 := by
  decide +kernel

/-- All 4 statutory Electoral Bonds provisions struck down unanimously in ADR v. Union of India (2024)
(RBI Act s. 31(3), RPA 1951 s. 29C, Companies Act 2013 s. 182, Income-tax Act 1961 s. 13A) remain printed in force on India Code. -/
theorem electoralBonds_all_printed_inForce : electoralBondsFaults.all Fault.ok = true := by
  simp only [electoralBondsFaults, List.all_cons, List.all_nil, Bool.and_true, f_adr_2024_rbi_s31_3_ok, f_adr_2024_rpa_s29c_ok, f_adr_2024_companies_s182_ok, f_adr_2024_incometax_s13a_ok]

/-- All 11 constitutional provisions struck down by the Supreme Court (Minerva Mills, L. Chandra Kumar,
NJAC, Kihoto Hollohan, P. Sambamurthy, Kesavananda Bharati, Rajendra N. Shah) remain printed in official bare text. -/
theorem basicStructure_const_faults_ok : basicStructureConstFaults.all Fault.ok = true := by
  simp only [basicStructureConstFaults, List.all_cons, List.all_nil, Bool.and_true, f_minerva_mills_1980_art368_4_ok, f_minerva_mills_1980_art368_5_ok, f_chandra_kumar_1997_art323a_2d_ok, f_chandra_kumar_1997_art323b_3d_ok, f_njac_2015_art124a_ok, f_njac_2015_art124b_ok, f_njac_2015_art124c_ok, f_kihoto_hollohan_1992_sch10_p7_ok, f_sambamurthy_1987_art371d_5_ok, f_kesavananda_minerva_art31c_ok, f_rajendra_shah_2021_part9b_ok]

/-- All 4 entire Acts struck down by the Supreme Court (NJAC Act 2014, National Tax Tribunal Act 2005,
IMDT Act 1983, Tamil Nadu Vanniyar Reservation Act 2021) remain marked in force on official India Code. -/
theorem entireActs_struckDown_still_inForce : entireActStruckDownFaults.all Fault.ok = true := by
  simp only [entireActStruckDownFaults, List.all_cons, List.all_nil, Bool.and_true, f_njac_2015_act_ok, f_madras_bar_2014_ntt_act_ok, f_sarbananda_sonowal_2005_imdt_act_ok, f_pmk_2022_tn_vanniyar_act_ok]

end IndianLaw.ScHoldings
