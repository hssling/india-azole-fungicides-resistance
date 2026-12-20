"""Reader 1 entry of the Q8 governance matrix (plan v0.2, 'Q8 rules') and the State plan audit.

Every quote is checked verbatim (whitespace-normalised) against the cited page of the cited source before writing.
Run: PYTHONPATH=src python src/08_governance.py
"""
import csv
import os
import re
from pathlib import Path

import fitz
import pandas as pd

from caz.governance import COLUMNS, NO_BODY, code_sequence, eml_not_on_nlem, unsettled, validate

ROOT = Path(__file__).resolve().parents[1]
REG = pd.read_csv(ROOT / "data/source_register.csv")
FILES = dict(zip(REG.source_id, REG.file))
# The 2025 AMRSN and NARS-Net reports are read from the study 23 archive (addresses and hashes in its register and in
# data/source_register.csv). Set CAZ_STUDY23_DIR to that repository's folder if it is not beside this one.
STUDY23_DIR = Path(os.environ.get("CAZ_STUDY23_DIR", ROOT.parent / "india-human-amr-networks-harmonisation"))
# the study 23 repository does not redistribute its PDFs: download them into <CAZ_STUDY23_DIR>/data_raw/sources/, or simply into
# this repository's data_raw/ (amrsn2025.pdf, narsnet2025.pdf; addresses and hashes in data/source_register.csv), which is used first
FILES.update({k: (ROOT / "data_raw" / f"{k}.pdf") if (ROOT / "data_raw" / f"{k}.pdf").exists()
              else STUDY23_DIR / "data_raw" / "sources" / f"{k}.pdf" for k in ("amrsn2025", "narsnet2025")})


def norm(s):
    return re.sub(r"\s+", " ", s).replace("\u2019", "'").strip()


def page_text(sid, pdf_page):
    if sid == "sap_mp_2019":  # scanned plan: quotes are checked against the committed OCR text
        return norm((ROOT / f"data/ocr/sap_mp_2019/p{pdf_page:03d}.txt").read_text(encoding="utf-8"))
    path = ROOT / FILES[sid]
    if not path.exists():
        raise SystemExit(f"{sid}: {path} not found; download it from the address in data/source_register.csv "
                         "(for amrsn2025/narsnet2025 set CAZ_STUDY23_DIR)")
    return norm(fitz.open(path)[pdf_page - 1].get_text())


C = "cibrc_guidelines"; N17 = "nap_amr_2017"; N25 = "nap_amr_2025"
EFSA = "efsa_2025"; FPPL = "who_fppl_2022"
B_CROSS = ("provide or perform a prior assessment of the risks for cross-resistance with antifungals used in human "
           "medicine before approving a new fungicide or renewing an existing approval")
B_REQ = ("consider including specific requirements related to the public health risks of antifungal resistance within "
         "regulatory requirements related to approval of new fungicides or renewal of existing approvals")
B_USE = ("Establishment of a mandatory reporting system at national level with the appropriate level of detail related "
         "to the substance/product used and its specific application (e.g. crop of application)")
B_GEN = "Strengthen genomic testing for the identification of ARAf strains involved and specific azole resistance mechanisms"
B_ENV = ("Screening of environments, including working environments in all domains, related personnel, "
         "domestic/non-domestic environments close to patients, farm/pet animals and their environment, including "
         "comparison with ARAf clinical isolates")
B_NET = ("Encourage the development of networks at the national and international level and participate in "
         "collaborative global and regional surveillance initiatives (e.g., WHO GLASS-AMR, GLASS-FUNGI, GLASS-EAR, and "
         "other regional platforms such as ReLAVRA and EARS-Net).")
B_OH = "Promote collaboration across sectors to address the impact of antifungal use on resistance across the One Health spectrum."
B_EML = "Ensure availability of quality antifungal drugs as per WHO EML."

# item: (india_now, source_id, page, quote, benchmark, benchmark_source, gap, body, mandate_source, action, horizon)
M = {
 "a1": ("The registration data requirements cover identity, risk to humans and the environment, efficacy and labelling; "
        "fungicide efficacy trials require at least 70% control. No requirement concerns resistance or cross-resistance "
        "relevant to medical antifungals (requirements read in full, image-only pages by OCR).",
        C, "pdf 2 (printed 567)",
        "data on identity of the insecticide (identity, composition, analysis and quality); data to assess risk to "
        "humans and the environment; data to assess efficacy of the product; and the packaging and labeling requirements",
        B_CROSS, EFSA, "absent", "Registration Committee (CIB&RC)", C,
        "Add to the data requirements for azole fungicides a statement of cross-resistance risk with medical azoles "
        "(at minimum, in vitro susceptibility testing of A. fumigatus by a standardised method), for new registrations "
        "and label expansions.", "short"),
 "a2": ("The data requirements do not provide for reviewing a registered fungicide on antifungal-resistance grounds; "
        "no review provision was found in the documents examined (the Insecticides Act 1968 itself was not examined).",
        C, "pdf 2 (printed 567)",
        "The requirement for registration usually includes data and information on proposed application",
        B_REQ, EFSA, "not found in the documents examined", NO_BODY, "",
        "Author's proposal: the Registration Committee, with the ICMR and NCDC fungal reference laboratories, to define "
        "when resistance findings in human or environmental surveillance trigger a review of an azole registration.",
        "medium"),
 "b1": ("Consumption is published by product row in tonnes of technical grade or formulation, not as active ingredient.",
        "dppqs_use", "sheet WebMaterialAug26, row 3",
        "Unit : M.T. (Tech. Grade/Formulation)", B_USE, EFSA, "partial", "DPPQS (Department of Agriculture and Farmers Welfare)",
        "dppqs_use",
        "Report azole consumption as tonnes of active ingredient, with the formulation strength used for the conversion.",
        "short"),
 "b2": ("The State-wise table gives total chemical pesticide consumption only; no State figure exists for any azole.",
        "dppqs_state", "sheet WebMaterialAug26, row 2",
        "STATE-WISE CONSUMPTION OF CHEMICAL PESTICIDES", B_USE, EFSA, "absent",
        "DPPQS (Department of Agriculture and Farmers Welfare)", "dppqs_state",
        "Publish State-wise consumption by active ingredient (azoles first), so that use can be matched to sampling sites.",
        "medium"),
 "b3": ("Mixtures appear as rows that are listed in some years and not others (for example hexaconazole with zineb, "
        "107 t in 2021-22 and none listed later), so totals for an azole change with listing, not only with use.",
        "dppqs_use", "sheet WebMaterialAug26, row 176",
        "Hexaconazole+Zineb", "no benchmark", "", "partial",
        "DPPQS (Department of Agriculture and Farmers Welfare)", "dppqs_use",
        "List every registered mixture every year (zero where none was used) and give each active's share.", "short"),
 "c1": ("72 of the 133 registered food uses of azoles (crop and azole pairs) have no MRL in the FSSAI regulations "
        "(study 24 census, register date 30 Sep 2026).",
        "study24_census", "census_pairs.csv, category registered_no_mrl",
        "registered_no_mrl", "no benchmark", "", "partial", "FSSAI", "fssai_ctr_2022",
        "Set MRLs for the 72 registered azole food uses that lack one, starting with crops eaten fresh.", "medium"),
 "d1": ("ICMR AMRSN reports azole susceptibility of A. fumigatus and A. flavus isolates.",
        "amrsn2025", "pdf 202 (printed 201)",
        "Almost all isolates of both species were susceptible to voriconazole", "no benchmark", "", "present",
        "", "", "", ""),
 "d2": ("NARS-Net fungal surveillance covers one genus, Candida, from blood; Aspergillus is not included.",
        "narsnet2025", "pdf 55 (printed 53)",
        "currently one fungal pathogen genus that is Candida spp. from blood specimens is included",
        B_NET, FPPL, "partial", "NCDC (National Programme on AMR Containment)", N25,
        "Add A. fumigatus azole susceptibility to NARS-Net, starting at sites in the States with the largest azole-treated "
        "crop area.", "medium"),
 "d3": ("Target-gene testing of A. fumigatus is reported for one isolate in one year (2025).",
        "amrsn2025", "pdf 205 (printed 204)",
        "One isolate of A. fumigatus with a raised voriconazole MIC (2 mg/L) was sequenced for mutations in the cyp51 gene.",
        B_GEN, EFSA, "partial", "ICMR AMRSN", N25,
        "Sequence the cyp51 gene of every A. fumigatus isolate with a raised azole MIC and report the result each year.",
        "short"),
 "e1": ("No national surveillance of resistant fungi in farm soil, crops or food was found; the national plan sets up "
        "environmental surveillance pilots without naming fungi.",
        N25, "pdf 229 (printed 203)",
        "Setting up the surveillance sites across geographies (pilots)", B_ENV, EFSA,
        "not found in the documents examined", "National One Health Mission partners (NCDC, ICAR, MoEF&CC and others)", N25,
        "Include azole-resistant A. fumigatus in the environmental surveillance pilots, with farm soil and crop-waste "
        "sites in the highest-ranked States.", "medium"),
 "e2": ("INFAAR (ICAR) covers livestock and fisheries without stating fungi; ICMR has published SOPs for veterinary "
        "mycology, but no network reports fungal results from animals, farms or crops.",
        N25, "pdf 45 (printed 19)",
        "The 2nd edition of SOPs of the network for bacteriology and mycology for the veterinary sector are available on "
        "ICMR website.", B_OH, FPPL, "partial", "ICAR (INFAAR)", N25,
        "State whether INFAAR covers fungi; if not, add azole susceptibility of A. fumigatus from farm environments, "
        "using the ICMR veterinary mycology SOPs.", "medium"),
 "f1": ("The 2017-2021 plan covers agriculture in general terms; fungi, antifungal medicines and agricultural fungicides "
        "are not mentioned (read in full, image-only pages by OCR).",
        N17, "pdf 23 (printed 20)",
        "address the use of and resistance to antimicrobial agents in human health, animal health, agriculture, food "
        "products and the environment", B_OH, FPPL, "absent", "MoHFW (NCDC)", N25,
        "Superseded by the 2025-2029 plan; carry the gap into its operational guidelines (item f2).", "short"),
 "f2": ("The 2025-2029 plan covers fungi and antifungal medicines (fungal reference laboratory, Candida, Aspergillus, "
        "the WHO fungal priority list) and stewardship in crops, but never mentions fungicides.",
        N25, "pdf 72 (printed 46)",
        "Establish antimicrobial stewardship programmes for rational use of antimicrobials in animals, food and crops",
        B_OH, FPPL, "partial", "MoHFW (NCDC) with the Department of Agriculture and Farmers Welfare", N25,
        "Name azole fungicides in the crop stewardship activity and assign their use data and environmental sampling to "
        "lead agencies with indicators.", "short"),
 "f3": ("Kerala's plan covers surveillance in crops but does not mention fungi, antifungal medicines or fungicides "
        "(read in full, image-only pages by OCR).",
        "sap_kerala_2018", "pdf 25 (printed 23)",
        "Strengthen resources for surveillance of AMR and antibiotics/residues in all sectors – human, veterinary, "
        "agriculture, crops, food, fisheries, and environment", B_OH, FPPL, "absent",
        "Kerala departments that wrote the plan (Agriculture, Animal Husbandry, Fisheries, Environment, Health)",
        "sap_kerala_2018",
        "At the next revision, add fungi, antifungal medicines and azole fungicides to the crop surveillance activity.",
        "short"),
 "f4": ("Madhya Pradesh's plan mentions fungi only in its definition of AMR and assigns antibiotic surveillance in crops "
        "to the Department of Agriculture; antifungals and fungicides are not mentioned (read as images by OCR).",
        "sap_mp_2019", "pdf 29",
        "Surveillance of antibiotic use and AMR in crops (Department of Agriculture)", B_OH, FPPL, "partial",
        "Madhya Pradesh Department of Agriculture", "sap_mp_2019",
        "Extend the crop surveillance activity from antibiotics to azole fungicide use.", "short"),
 "f5": ("Delhi's plan mentions fungicides only as a label under which antibiotics are sold, plans environmental AMR "
        "surveillance and restricts antibiotics in crops; fungi and antifungal medicines are not mentioned.",
        "sap_delhi_2020", "pdf 45",
        "Establish AMR surveillance network in environment, including different point and non-point sources",
        B_OH, FPPL, "partial", "Delhi agencies named for environmental surveillance (DPCC and others)", "sap_delhi_2020",
        "Include azole-resistant A. fumigatus in the planned environmental surveillance network.", "short"),
 "g1": ("Of the four azoles on the WHO Model List (24th), NLEM 2022 lists clotrimazole, fluconazole and itraconazole but "
        "not voriconazole, which WHO lists for invasive and chronic pulmonary aspergillosis (WHO's topical miconazole is "
        "listed with imidazole alternatives, which clotrimazole covers).",
        "nlem_2022_list", "pdf 28 (printed 27)",
        "Itraconazole", B_EML, FPPL, "partial", "ICMR and DHR (NLEM revision)", N25,
        "Consider voriconazole for the next NLEM revision, with access to azole susceptibility testing.", "short"),
}

# Action review (data/governance_review.md): fields replaced after the sonnet action reviewer's points.
# item: {field index: new value}; indexes: 7 body, 8 mandate_source, 9 action, 10 horizon, 0 india_now
DPPQS_P = "Author's proposal: DPPQS (Department of Agriculture and Farmers Welfare), which publishes these tables, to "
REVIEW = {
 "a1": {9: "Require registrants of azole fungicides to submit available cross-resistance data with medical azoles, or "
           "a reasoned risk statement, with the test method to be specified by the Registration Committee with the "
           "national fungal reference laboratory.", 10: "medium"},
 "a2": {9: "Author's proposal: the Registration Committee, with the national reference laboratory for fungal AMR "
           "(Vallabhbhai Patel Chest Institute) and ICMR, to define when resistance findings from human or "
           "environmental surveillance trigger a review of an azole registration."},
 "b1": {7: NO_BODY, 8: "", 10: "medium",
        9: DPPQS_P + "report azole consumption as tonnes of active ingredient, using the strengths in the registration "
           "records."},
 "b2": {7: NO_BODY, 8: "", 10: "medium",
        9: DPPQS_P + "publish State-wise consumption by active ingredient, starting with azoles."},
 "b3": {7: NO_BODY, 8: "", 10: "medium",
        9: DPPQS_P + "list every mixture each year (zero where none was used) with each active ingredient's share."},
 "c1": {0: "72 of the 133 registered food uses of azoles (one azole on one food crop, study 24 census, register "
           "date 30 Sep 2026) have no MRL in the FSSAI regulations.",
        9: "Set MRLs for the 72 registered azole food uses that lack one, or publish the reason for not setting them."},
 "d2": {9: "Add A. fumigatus azole susceptibility testing to NARS-Net fungal surveillance, with confirmation at the "
           "fungal reference laboratory, starting at sites with mycology capacity."},
 "d3": {9: "Sequence cyp51A, including its promoter, in every A. fumigatus isolate above the clinical breakpoint or "
           "epidemiological cut-off, and report the results each year."},
 "e1": {7: "National One Health Mission (PSA office) with NCDC, ICAR and MoEF&CC",
        9: "Include azole-resistant A. fumigatus in the environmental surveillance pilots, with farm soil and crop-waste "
           "sites; azole-treated crop area by State can serve as a sampling frame. Results would show whether, and "
           "where, resistant isolates occur outside hospitals."},
 "e2": {0: "INFAAR (ICAR) is a network of veterinary and fisheries laboratories whose stated scope does not mention "
           "fungi; the national plan refers to network SOPs for veterinary bacteriology and mycology, but no network "
           "reports fungal results from animals or farms.",
        9: "State whether INFAAR covers fungi (environmental sampling is proposed under e1).", 10: "short"},
 "f1": {7: NO_BODY, 8: "", 10: "medium",
        9: "None: the plan expired in 2021 and is replaced by the 2025-2029 plan (item f2)."},
 "f2": {7: NO_BODY, 8: "", 10: "medium",
        9: "Author's proposal: name azole fungicides in the plan's crop stewardship activity, with the Department of "
           "Agriculture and Farmers Welfare and ICAR as leads and indicators for use data and environmental sampling."},
 "f3": {7: NO_BODY, 8: "", 10: "medium",
        9: "Author's proposal: at the next revision, add fungi, antifungal medicines and azole fungicides to the crop "
           "surveillance item (2.22)."},
 "f4": {9: "Add antifungal resistance and azole fungicide use to the crop surveillance activity assigned to the "
           "Department of Agriculture.", 10: "medium"},
 "f5": {7: "Delhi Environment Department and DPCC (named for environmental AMR data)",
        9: "Include azole-resistant A. fumigatus in the planned environmental AMR surveillance network."},
 "g1": {7: "Standing National Committee on Medicines (DHR/ICMR)", 8: "nlem_2022",
        9: "Consider adding voriconazole at the next NLEM review."},
}
for _it, _ch in REVIEW.items():
    _v = list(M[_it])
    for _k, _val in _ch.items():
        _v[_k] = _val
    M[_it] = tuple(_v)

# Author check (19 Dec 2026; docs/AUTHOR_HOLD_v2.md, docs/AUTHOR_REVIEW_2026-12-19.md): applied after the action
# review. Field indexes: 0 india_now, 1 source_id, 2 page, 3 quote, 6 gap, 7 body, 8 mandate_source, 9 action, 10 horizon
AP = "Author's proposal: "
AUTHOR = {
 "a1": {0: "The registration data requirements examined (CIB&RC guidelines, 2022) cover identity, risks to humans and the "
           "environment, efficacy and labelling (fungicide efficacy trials need at least 70% control, pdf 21, printed "
           "586). They contain no requirement concerning resistance or cross-resistance relevant to medical antifungals "
           "(guidelines read in full; image-only pages by OCR).",
        9: "Require applicants for azole fungicide registration to assess potential cross-resistance to medical azoles, "
           "submit available evidence and explain any evidence gaps. The Registration Committee should specify the "
           "assessment criteria, with advice from the fungal reference laboratory (author's proposal)."},
 "a2": {0: "No review provision was found in the documents examined, which set data requirements for applications. The "
           "Insecticides Act 1968 (sections 9(3C) and 27), which gives general powers to vary registration conditions "
           "and to act on public safety, was outside the documents examined; no explicit antifungal-resistance trigger "
           "was identified at the author check.",
        9: AP + "ask the Registration Committee, in consultation with the competent government authorities, ICMR and "
           "the national fungal AMR reference laboratory, to specify which surveillance findings warrant referral for "
           "review of an existing azole registration and who decides on action."},
 "b1": {9: AP + "DPPQS should collect quantities by formulation and strength, distinguish technical material from "
           "formulated products, and publish tonnes of each azole active ingredient, identifying coverage and "
           "unresolved quantities."},
 "b2": {0: "The State table reports total chemical pesticide consumption without an azole-specific breakdown.",
        9: AP + "DPPQS should publish annual consumption by State or Union Territory and active ingredient, starting "
           "with azoles, and identify missing returns."},
 "b3": {0: "Mixture rows mix blank cells and reported zeros: hexaconazole with zineb is 106.95 t, blank, 11.34 t, 0 t "
           "and 0 t from 2021-22 to 2025-26 (the last year provisional), so a missing value cannot be told from no use.",
        9: AP + "DPPQS should use consistent mixture identifiers across years, state each ingredient's share, and "
           "distinguish confirmed zero consumption from missing or unreported values."},
 "c1": {0: "72 of 133 registered azole-food crop pairs lacked a matching explicit MRL in the census (study 24, register "
           "date 30 Sep 2026); the regulations apply a default tolerance of 0.01 mg/kg where no MRL has been fixed "
           "(fssai_ctr_2022, pdf 39). The count establishes neither unsafe food nor a regulatory vacuum.",
        9: "FSSAI should review the 72 flagged pairs, identify the limit or default provision applicable to each, and "
           "publish the rationale and evidence needs for setting or revising an explicit MRL."},
 "d1": {0: "AMRSN reported azole testing of Aspergillus in 8 of 9 years (2018 not reported); the 2025 table covers "
           "A. fumigatus and A. flavus and gives wild-type percentages, which are not clinical susceptibility "
           "estimates. Coded present for the existence of testing; breadth and years are assessed under d2 and d3."},
 "d2": {9: "NCDC should introduce A. fumigatus azole susceptibility surveillance at NARS-Net sites with mycology "
           "capacity and arrange reference-laboratory confirmation of suspected resistance."},
 "d3": {0: "The 2025 report sequenced the cyp51 gene of one A. fumigatus isolate; no other year reports target-gene "
           "testing of A. fumigatus.",
        9: "AMRSN should assess its capacity for resistance-mechanism surveillance and report annually how many isolates "
           "met its criteria, how many were assessed and what was found, reporting clinical resistance and non-wild-type "
           "results separately."},
 "e1": {0: "Neither network reported sampling farm soil, crops or food in the 18 network-years examined; the national "
           "plan proposes environmental surveillance pilots across sectors without naming fungi or a fungal lead.",
        7: NO_BODY, 8: "",
        9: AP + "ask the National One Health Mission to coordinate inclusion of azole-resistant A. fumigatus in planned "
           "environmental surveillance with NCDC, ICAR and MoEF&CC, using registration-weighted crop area to help "
           "prioritise States and identifying eligible sites separately."},
 "e2": {0: "INFAAR (ICAR) surveilled E. coli, S. aureus, Aeromonas and Vibrio in livestock and fisheries in 2019-2022; "
           "no document examined shows a national agricultural or animal network collecting or reporting fungal AMR "
           "data. The national plan refers to network SOPs for veterinary mycology, which do not establish an operating "
           "network.",
        1: "infaar_2019_2022", 2: "pdf 11 (printed 1)",
        3: "Sampling frame and SOPs were framed for the Animal Sciences and Fisheries Sector for the pathogens-E.coli, "
           "Staphylococcus aureus, Aeromonas and Vibrio.",
        6: "not found in the documents examined",
        9: "ICAR should publish INFAAR's current organism list and state whether the network collects and reports "
           "fungal AMR data."},
 "f1": {0: "The 2017-2021 plan covers agriculture in general terms; fungi, antifungal medicines and agricultural "
           "fungicides are not mentioned (read in full, image-only pages by OCR). Historical comparator: excluded from "
           "actionable counts; its horizon is a coding convention.",
        9: "No current action. The 2025-2029 plan supersedes this plan. See f2."},
 "f2": {9: AP + "name agricultural azole fungicides in crop stewardship under the 2025-2029 plan, and ask the Department "
           "of Agriculture and Farmers Welfare and ICAR to coordinate annual reporting on use-data coverage and "
           "environmental surveillance participation."},
 "f3": {9: AP + "at the next revision of Kerala's item 2.22, include fungal resistance across sectors, track antifungal "
           "medicine use in health care, and record agricultural azole use in crops."},
 "f4": {0: "Madhya Pradesh's 2019 plan mentions fungi only in the Principal Secretary's introductory message (pdf 11) "
           "and assigns surveillance of antibiotic use and AMR in crops to the Department of Agriculture (pdf 29); "
           "antifungals and fungicides are not mentioned (read by OCR). The 2026-2030 plan is reported separately as a "
           "dated update.",
        9: AP + "in implementing the current Madhya Pradesh plan, ask the agriculture and health departments to link "
           "reporting on agricultural azole use with fungal resistance surveillance."},
 "f5": {0: "Delhi's plan uses 'fungicides' only as a term for antibiotics marketed to farmers (term only, pdf 25, printed "
           "23), plans an environmental AMR surveillance network and restricts antibiotics in crops; fungi and "
           "antifungal medicines are not mentioned.",
        7: NO_BODY, 8: "", 10: "medium",
        9: AP + "ask Delhi's Environment Department, DPCC and CPCB to assess whether the planned environmental AMR "
           "network can include azole-resistant A. fumigatus, identify a lead laboratory and cost the expansion."},
 "g1": {0: "NLEM 2022 contains three of the four study azoles listed in WHO EML section 6.3 (clotrimazole, fluconazole, "
           "itraconazole; not voriconazole, which WHO lists for invasive and chronic pulmonary aspergillosis). WHO "
           "section 13.1 lists topical miconazole with D01AC imidazole alternatives, of which topical clotrimazole is on "
           "NLEM (11.1.1); this is therapeutic coverage, not an exact-name match.",
        7: "Standing National Committee on Medicines (constituted by MoHFW for the NLEM revision)"},
}
for _it, _ch in AUTHOR.items():
    _v = list(M[_it])
    for _k, _val in _ch.items():
        _v[_k] = _val
    M[_it] = tuple(_v)

# Wording revisions after the pre-submission review of 20 Dec 2026 (DEV-8); codes, bodies, actions and horizons unchanged.
REVISION = {
 # DEV-10 (20 Dec 2026, after release v2.1.0): the Insecticides Act 1968 read for a2; both readers coded partial
 "a2": {0: "The Insecticides Act 1968 lets the Registration Committee vary the conditions of a registration having regard "
           "to efficacy and safety to human beings and animals (s. 9(3C)); lets the Central or a State Government prohibit "
           "sale or use, and the Central Government, after consulting the Registration Committee, cancel a registration, "
           "where use is likely to involve risk to human beings or animals (s. 27); and lets the Central Government revise "
           "a Registration Committee decision for legality or propriety within one year (s. 11). None names resistance or "
           "cross-resistance to medical antifungals; the word resistance does not appear in the Act. The data requirements "
           "examined contain no review provision.",
        1: "insecticides_act_1968", 2: "pdf 7 (s. 9(3C); s. 27 on pdf 12)",
        3: "The Registration Committee may, having regard to the efficacy of the insecticide and its safety to human beings "
           "and animals, vary the conditions subject to which a certificate of registration has been granted",
        6: "partial", 7: "Registration Committee (CIB&RC); Central Government (s. 27)", 8: "insecticides_act_1968",
        9: "The Registration Committee, advised by the Central Insecticides Board, to state whether cross-resistance to "
           "medical antifungals is a risk to human beings under sections 9(3C) and 27, and which surveillance findings "
           "would prompt review of an azole registration.",
        10: "medium"},
 "d1": {0: "AMRSN reported azole testing of Aspergillus in 8 of 9 years (2018 not reported); the 2025 table covers "
           "A. fumigatus and A. flavus and gives wild-type percentages, which are not clinical susceptibility estimates. "
           "Coded present for the existence of testing in AMRSN; species breadth is not a separate item (d2 asks about "
           "NARS-Net, d3 about target-gene testing)."},
 "d3": {0: "The 2025 report sequenced the cyp51 gene of one A. fumigatus isolate; no other year reports target-gene "
           "testing of A. fumigatus. Coded partial under the prespecified definition (addressed for part of the scope): "
           "testing was reported, but once and for one isolate."},
 "b3": {0: "Mixture rows mix blank cells and reported zeros: hexaconazole with zineb is 106.95 t, blank, 11.34 t, 0 t "
           "and 0 t from 2021-22 to 2025-26 (the last year provisional). Blank cells were treated as unreported and "
           "recorded zeros were retained; the tables do not say whether a blank means no use or no return."},
}
for _it, _ch in REVISION.items():
    _v = list(M[_it])
    for _k, _val in _ch.items():
        _v[_k] = _val
    M[_it] = tuple(_v)

# Documented general function of each named body (page and passage), checked verbatim like the quotes. The passage shows a
# remit for the general function; the azole-specific action in the matrix is the author's proposal unless the passage names it.
MANDATES = {
 "a2": ("insecticides_act_1968", "pdf 7", "The Registration Committee may, having regard to the efficacy of the insecticide and "
        "its safety to human beings and animals, vary the conditions subject to which a certificate of registration has been granted",
        "varies the conditions of an existing registration on efficacy and safety grounds (s. 9(3C))"),
 "a1": ("cibrc_guidelines", "pdf 2", "Annexure-10.58.1 Guidelines/Data requirement for grant of registration under various "
        "categories", "data requirements for registration are set in Registration Committee minutes (440th meeting)"),
 "c1": ("fssai_ctr_2022", "pdf 81", "Substituted by notification no. F.No. P.15025/264/13-PA/FSSAI, dated the 4th "
        "November, 2015", "the residue regulations are amended by FSSAI notification"),
 "d2": ("nap_amr_2025", "pdf 44", "The National AMR surveillance network (NARS-Net) established under the NCDC coordinated "
        "National Programme on AMR Containment", "NCDC coordinates NARS-Net"),
 "d3": ("nap_amr_2025", "pdf 45", "detailed understanding of underlying mechanisms of resistance and molecular "
        "characteristics", "AMRSN's stated aims include resistance mechanisms"),
 "e2": ("nap_amr_2025", "pdf 46", "The objective of INFAAR is to generate nationwide, structured, quality data through "
        "surveillance and research on AMR, specific to livestock and fisheries sectors", "ICAR's INFAAR surveils AMR in "
        "livestock and fisheries"),
 "f4": ("sap_mp_2019", "pdf 29", "Surveillance of antibiotic use and AMR in crops (Department of Agriculture)",
        "2019 plan assigns crop antibiotic and AMR surveillance; a role for the current plan is proposed"),
 "g1": ("nlem_2022", "pdf 15", "Ministry of Health & Family Welfare (MoHFW), Government of India, constituted Standing "
        "National Committee on Medicines (SNCM)", "SNCM revises the NLEM"),
}

QUOTE_CHECK_SKIP = {"b1", "b2", "b3", "c1"}  # spreadsheet cells, checked by check_cells()


def check_cells():
    use = pd.read_excel(ROOT / "data_raw/dppqs_pesticidewise_consumption_2021-26.xlsx", header=None)
    st = pd.read_excel(ROOT / "data_raw/dppqs_statewise_consumption_2021-26.xlsx", header=None)
    cen = pd.read_csv(ROOT / "data/study24/census_pairs.csv")
    assert str(use.iloc[2, 0]).strip() == M["b1"][3]
    assert str(st.iloc[1, 0]).strip() == M["b2"][3]
    assert str(use.iloc[175, 1]).strip() == M["b3"][3]
    assert M["c1"][3] in set(cen["category"])


def main():
    check_cells()
    bad = []
    for it, v in M.items():
        if it in QUOTE_CHECK_SKIP:
            continue
        sid, page, quote = v[1], v[2], v[3]
        n = int(re.match(r"pdf (\d+)", page).group(1))
        if norm(quote) not in page_text(sid, n):
            bad.append(it)
    if bad:
        raise SystemExit(f"quotes not found verbatim: {bad}")
    for it, (sid, page, passage, _scope) in MANDATES.items():
        if sid != M[it][8]:
            bad.append(f"{it} mandate source")
        elif norm(passage) not in page_text(sid, int(re.match(r"pdf (\d+)", page).group(1))):
            bad.append(f"{it} mandate passage")
    if bad:
        raise SystemExit(f"quotes not found verbatim: {bad}")
    pd.DataFrame([{"item": it, "mandate_source": v[0], "mandate_page": v[1], "mandate_passage": v[2], "documented_function": v[3]}
                  for it, v in MANDATES.items()]).to_csv(ROOT / "data/governance_mandates.csv", index=False)
    rows = [dict(zip(COLUMNS, (it[0], it) + v)) for it, v in M.items()]
    m = pd.DataFrame(rows, columns=list(COLUMNS))
    probs = validate(m, set(REG.source_id))
    if probs:
        raise SystemExit("\n".join(probs))
    m.to_csv(ROOT / "data/governance_matrix.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    m.to_csv(ROOT / "outputs/t_governance.csv", index=False)
    miss = eml_not_on_nlem(pd.read_csv(ROOT / "outputs/t_medicines.csv", dtype=str).fillna(""))
    if not all(x in M["g1"][0] for x in miss):
        raise SystemExit(f"g1 text does not name {miss} (outputs/t_medicines.csv)")
    r2 = ROOT / "data/governance_reader2.csv"
    if r2.exists() and unsettled(m, pd.read_csv(r2, dtype=str).fillna("")):
        raise SystemExit("reader 2 disagreements without a settlement note")
    code_sequence(m, pd.read_csv(r2, dtype=str).fillna("")).to_csv(ROOT / "data/governance_code_sequence.csv", index=False)
    print("matrix rows", len(m))


if __name__ == "__main__":
    main()
