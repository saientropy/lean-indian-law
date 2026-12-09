#!/usr/bin/env python3
"""Build the static data layer and global cross-jurisdiction routing index for docs/.

Reads:
  - build/citizen/rules_verified.json  (58 Lean 4 kernel-verified citizen authority rules)
  - build/citizen/repealed_lookup.json (45 repealed/struck-down Indian laws & successors)
  - tools/build_citizen_app.py         (canonical 37-jurisdiction JURISDICTIONS directory)
  - docs/data/manifest.json            (50-jurisdiction shard manifest)
  - docs/data/shards/*.json.gz         (50 gzipped compact legal-norm shards)

Writes:
  - docs/data/rules.json               (minified UTF-8 JSON, 58 rules intact)
  - docs/data/repealed.json            (minified UTF-8 JSON, 45 entries intact)
  - docs/data/jurisdictions.json       (minified UTF-8 JSON, 37 jurisdictions intact)
  - docs/data/global-index.json.gz     (deterministic gzipped cross-India routing index)
"""

from __future__ import annotations

import ast
import collections
import gzip
import hashlib
import io
import json
import re
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RULES_SRC = ROOT / "build" / "citizen" / "rules_verified.json"
REPEALED_SRC = ROOT / "build" / "citizen" / "repealed_lookup.json"
APP_BUILDER_SRC = ROOT / "tools" / "build_citizen_app.py"
MANIFEST_PATH = ROOT / "docs" / "data" / "manifest.json"
DOCS_DIR = ROOT / "docs"
DATA_DIR = DOCS_DIR / "data"

RULES_OUT = DATA_DIR / "rules.json"
REPEALED_OUT = DATA_DIR / "repealed.json"
JURISDICTIONS_OUT = DATA_DIR / "jurisdictions.json"
GLOBAL_INDEX_OUT = DATA_DIR / "global-index.json.gz"

TARGET_KEYWORD_COUNT = 520
TOP_SHARDS_PER_KEYWORD = 15

RE_WORD = re.compile(r"[a-z]+")

# High-signal Indian civic, constitutional, regulatory, and legal keywords.
CURATED_KEYWORDS: list[str] = [
    # Core civic / police / criminal / rights
    "arrest", "bail", "fir", "police", "custody", "warrant", "summons", "search",
    "seizure", "detention", "remand", "handcuff", "confession", "charge", "trial",
    "prison", "jail", "parole", "murder", "theft", "robbery", "assault", "trespass",
    "cheating", "forgery", "extortion", "kidnapping", "stalking", "harassment",
    "defamation", "sedition", "conspiracy", "abetment", "contempt", "perjury",
    "evidence", "witness", "affidavit", "oath", "complaint", "cognizable",
    "magistrate", "prosecution", "acquittal", "conviction", "sentence", "fine",
    "imprisonment", "penalty", "offence", "crime", "criminal", "victim",
    # Anti-corruption / governance / RTI / citizen charter
    "bribe", "corruption", "rti", "information", "appeal", "vigilance", "lokpal",
    "lokayukta", "whistleblower", "misconduct", "suspension", "dismissal",
    "grievance", "ombudsman", "transparency", "audit", "tender", "procurement",
    "certificate", "passport", "visa", "citizenship", "foreigner", "emigration",
    # Transport / traffic / RTO
    "traffic", "driving", "license", "licence", "challan", "vehicle", "rto",
    "motor", "transport", "helmet", "accident", "highway", "toll", "railway",
    "aviation", "airport", "shipping", "port", "metro",
    # Tax / GST / customs / revenue
    "tax", "gst", "income", "customs", "excise", "tariff", "cess", "surcharge",
    "stamp", "duty", "import", "export", "assessment", "exemption", "rebate",
    "deduction", "tds", "refund", "evasion", "smuggling", "revenue", "audit",
    # Banking / finance / loans / capital markets / insurance
    "bank", "loan", "recovery", "cheque", "interest", "insurance", "credit",
    "debit", "deposit", "withdrawal", "mortgage", "pledge", "hypothecation",
    "guarantor", "guarantee", "collateral", "auction", "foreclosure", "insolvency",
    "bankruptcy", "debt", "borrower", "lender", "lending", "npa", "kyc", "upi",
    "payment", "remittance", "forex", "currency", "fema", "laundering",
    "benami", "rbi", "sebi", "irdai", "shares", "securities", "dividend",
    "debenture", "mutual", "broker", "insider", "takeover", "merger", "listing",
    "premium", "policyholder", "nominee", "claim", "annuity", "chit", "moneylender",
    # Property / housing / land / municipal
    "rent", "tenant", "landlord", "eviction", "property", "land", "registration",
    "demolition", "encroachment", "acquisition", "compensation", "rehabilitation",
    "mutation", "lease", "tenancy", "housing", "apartment", "builder", "rera",
    "allotment", "partition", "succession", "inheritance", "will", "probate",
    "easement", "nuisance", "zoning", "building", "construction", "municipal",
    "municipality", "panchayat", "cantonment", "slum",
    # Labour / employment / social security
    "salary", "wages", "maternity", "gratuity", "pf", "provident", "pension",
    "bonus", "overtime", "leave", "retrenchment", "layoff", "termination",
    "strike", "lockout", "union", "labour", "worker", "employee", "employer",
    "workman", "apprentice", "contract", "contractor", "factory", "mine",
    "plantation", "shop", "establishment", "safety", "compensation", "esic",
    "epfo", "allowance", "promotion", "seniority", "recruitment", "reservation",
    # Consumer / commerce / corporate / IP
    "consumer", "warranty", "defect", "deficiency", "misleading", "advertisement",
    "price", "packaging", "weight", "measure", "essential", "ration", "hoarding",
    "company", "director", "shareholder", "partnership", "llp", "msme", "startup",
    "cooperative", "society", "trust", "charity", "endowment", "waqf",
    "competition", "cartel", "monopoly", "arbitration", "mediation", "conciliation",
    "tribunal", "patent", "copyright", "trademark", "design", "franchise",
    "insolvency", "liquidation", "winding",
    # Health / medical / food / drugs
    "hospital", "medical", "doctor", "nurse", "patient", "clinic", "clinical",
    "pharmacy", "drug", "medicine", "vaccine", "epidemic", "quarantine",
    "ambulance", "blood", "organ", "transplant", "abortion", "surrogacy",
    "mental", "disability", "food", "adulteration", "fssai", "tobacco", "liquor",
    "alcohol", "narcotic", "smoking", "sanitation", "sewage",
    # Education / universities
    "college", "university", "school", "education", "student", "teacher", "fees",
    "fee", "tuition", "scholarship", "admission", "examination", "degree",
    "hostel", "ragging", "accreditation", "curriculum", "literacy",
    # Digital / privacy / telecom / media
    "aadhaar", "privacy", "data", "cyber", "digital", "internet", "computer",
    "electronic", "signature", "biometric", "surveillance", "interception",
    "telecom", "trai", "spectrum", "broadband", "broadcast", "cable", "cinema",
    "press", "newspaper", "journalist", "publication", "obscenity", "fraud",
    # Environment / energy / utilities / agriculture
    "electricity", "power", "meter", "tariff", "water", "irrigation", "canal",
    "river", "groundwater", "pollution", "environment", "forest", "wildlife",
    "sanctuary", "timber", "mining", "quarry", "petroleum", "coal", "gas",
    "atomic", "solar", "waste", "hazardous", "effluent", "emission", "noise",
    "biodiversity", "coastal", "wetland", "disaster", "agriculture", "farmer",
    "crop", "seed", "fertilizer", "pesticide", "dairy", "cattle", "fisheries",
    "animal", "cruelty",
    # Family / women / children / vulnerable groups
    "marriage", "divorce", "maintenance", "alimony", "dowry", "domestic",
    "violence", "women", "widow", "child", "minor", "juvenile", "adoption",
    "guardian", "guardianship", "trafficking", "bonded", "transgender", "senior",
    "elderly", "caste", "tribe", "tribal", "minority", "atrocity", "untouchability",
    # Elections / constitution / courts / legal profession
    "election", "vote", "voter", "ballot", "candidate", "constituency",
    "parliament", "legislature", "governor", "president", "minister", "speaker",
    "constitution", "fundamental", "writ", "habeas", "mandamus", "certiorari",
    "injunction", "limitation", "court", "judge", "advocate", "lawyer", "notary",
    "jurisdiction", "decree", "judgment", "execution", "attachment", "revision",
    "review", "suo", "pil", "legal", "aid",
    # Miscellaneous high-frequency civic domains
    "firearm", "arms", "explosive", "gambling", "lottery", "hotel", "restaurant",
    "tourism", "heritage", "monument", "religion", "temple", "postal", "courier",
    "warehouse", "brokerage", "securities", "derivatives", "commodity",
]

# Explicit morphological/synonym word-token expansions for curated keywords.
# Maps canonical keyword -> set of exact lowercase word tokens that count toward it.
KEYWORD_TOKEN_EXPANSIONS: dict[str, set[str]] = {
    "arrest": {"arrest", "arrests", "arrested", "arresting"},
    "bail": {"bail", "bailable", "bails"},
    "fir": {"fir", "firs"},
    "police": {"police", "policeman", "policemen", "policing"},
    "passport": {"passport", "passports"},
    "bribe": {"bribe", "bribes", "bribed", "bribery", "bribing"},
    "corruption": {"corruption", "corrupt", "corruptly"},
    "traffic": {"traffic"},
    "trafficking": {"trafficking", "trafficker", "traffickers"},
    "driving": {"driving", "drive", "driver", "drivers"},
    "license": {"license", "licenses", "licensed", "licensing", "licence", "licences", "licenced", "licencing"},
    "licence": {"licence", "licences", "licenced", "licencing", "license", "licenses", "licensed", "licensing"},
    "challan": {"challan", "challans"},
    "vehicle": {"vehicle", "vehicles"},
    "rto": {"rto", "rtos"},
    "tax": {"tax", "taxes", "taxed", "taxing", "taxation", "taxable", "taxpayer", "taxpayers"},
    "gst": {"gst", "cgst", "sgst", "igst", "utgst", "gstin", "gstn"},
    "bank": {"bank", "banks", "banking", "banker", "bankers"},
    "loan": {"loan", "loans", "loanee", "loanees"},
    "recovery": {"recovery", "recoveries", "recover", "recovered", "recovering", "recoverable"},
    "cheque": {"cheque", "cheques"},
    "insurance": {"insurance", "insurer", "insurers", "insured", "insuring"},
    "rent": {"rent", "rents", "rental", "rentals", "rented", "renting"},
    "tenant": {"tenant", "tenants", "tenancy", "tenancies"},
    "landlord": {"landlord", "landlords"},
    "eviction": {"eviction", "evictions", "evict", "evicted", "evicting"},
    "property": {"property", "properties"},
    "land": {"land", "lands", "landholder", "landholders"},
    "registration": {"registration", "registrations", "register", "registered", "registering", "registrar"},
    "demolition": {"demolition", "demolitions", "demolish", "demolished", "demolishing"},
    "salary": {"salary", "salaries", "salaried"},
    "wages": {"wage", "wages"},
    "pf": {"pf", "epf", "epfo", "gpf", "ppf"},
    "consumer": {"consumer", "consumers"},
    "refund": {"refund", "refunds", "refunded", "refunding", "refundable"},
    "warranty": {"warranty", "warranties"},
    "hospital": {"hospital", "hospitals", "hospitalisation", "hospitalization"},
    "doctor": {"doctor", "doctors"},
    "college": {"college", "colleges"},
    "university": {"university", "universities"},
    "fees": {"fee", "fees"},
    "fee": {"fee", "fees"},
    "aadhaar": {"aadhaar", "aadhar", "uidai"},
    "appeal": {"appeal", "appeals", "appealed", "appealing", "appellant", "appellants", "appellate"},
    "pension": {"pension", "pensions", "pensioner", "pensioners", "pensionable"},
    "telecom": {"telecom", "telecommunication", "telecommunications"},
    "pollution": {"pollution", "pollutant", "pollutants", "pollute", "polluted", "polluting"},
    "environment": {"environment", "environmental"},
    "forest": {"forest", "forests", "forestry"},
    "marriage": {"marriage", "marriages", "married", "marry"},
    "divorce": {"divorce", "divorces", "divorced"},
    "violence": {"violence", "violent"},
    "women": {"woman", "women"},
    "child": {"child", "children"},
    "education": {"education", "educational"},
    "election": {"election", "elections", "electoral"},
    "vote": {"vote", "votes", "voted", "voter", "voters", "voting"},
    "voter": {"voter", "voters"},
    "defamation": {"defamation", "defamatory", "defame", "defamed"},
    "cyber": {"cyber", "cybercrime", "cybersecurity"},
    "fraud": {"fraud", "frauds", "fraudulent", "fraudulently"},
    "contract": {"contract", "contracts", "contracted", "contracting", "contractual"},
    "company": {"company", "companies"},
    "shares": {"share", "shares", "shareholder", "shareholders", "shareholding"},
    "customs": {"customs"},
    "import": {"import", "imports", "imported", "importer", "importers", "importing", "importation"},
    "export": {"export", "exports", "exported", "exporter", "exporters", "exporting", "exportation"},
    "municipal": {"municipal", "municipality", "municipalities"},
    "water": {"water", "waters"},
    "food": {"food", "foods", "foodstuff", "foodstuffs", "foodgrain", "foodgrains"},
    "drug": {"drug", "drugs"},
    "murder": {"murder", "murders", "murdered", "murderer"},
    "theft": {"theft", "thefts"},
    "assault": {"assault", "assaults", "assaulted", "assaulting"},
    "trespass": {"trespass", "trespasses", "trespassed", "trespasser", "trespassers", "trespassing"},
    "offence": {"offence", "offences", "offense", "offenses"},
    "labour": {"labour", "labor", "labourer", "labourers"},
    "worker": {"worker", "workers"},
    "employee": {"employee", "employees"},
    "employer": {"employer", "employers"},
    "workman": {"workman", "workmen"},
    "penalty": {"penalty", "penalties", "penal"},
    "fine": {"fine", "fines", "fined"},
    "court": {"court", "courts"},
    "judge": {"judge", "judges", "judicial", "judiciary"},
    "tribunal": {"tribunal", "tribunals"},
    "advocate": {"advocate", "advocates"},
    "lawyer": {"lawyer", "lawyers"},
    "witness": {"witness", "witnesses"},
    "warrant": {"warrant", "warrants"},
    "summons": {"summon", "summons", "summonses", "summoned"},
    "complaint": {"complaint", "complaints", "complainant", "complainants"},
    "claim": {"claim", "claims", "claimant", "claimants", "claimed"},
    "deposit": {"deposit", "deposits", "deposited", "depositor", "depositors"},
    "mortgage": {"mortgage", "mortgages", "mortgaged", "mortgagee", "mortgagor"},
    "auction": {"auction", "auctions", "auctioned"},
    "debt": {"debt", "debts", "debtor", "debtors"},
    "school": {"school", "schools"},
    "student": {"student", "students"},
    "teacher": {"teacher", "teachers"},
    "patient": {"patient", "patients"},
    "farmer": {"farmer", "farmers"},
    "crop": {"crop", "crops"},
    "seed": {"seed", "seeds"},
    "animal": {"animal", "animals"},
    "mine": {"mine", "mines", "mining", "miner", "miners"},
    "factory": {"factory", "factories"},
    "shop": {"shop", "shops"},
    "building": {"building", "buildings"},
    "panchayat": {"panchayat", "panchayats"},
    "director": {"director", "directors"},
    "shareholder": {"shareholder", "shareholders"},
    "broker": {"broker", "brokers", "brokerage"},
    "dividend": {"dividend", "dividends"},
    "debenture": {"debenture", "debentures"},
    "patent": {"patent", "patents", "patented"},
    "trademark": {"trademark", "trademarks"},
    "copyright": {"copyright", "copyrights"},
    "crime": {"crime", "crimes", "criminal", "criminals"},
    "prison": {"prison", "prisons", "prisoner", "prisoners"},
    "jail": {"jail", "jails", "jailer"},
    "victim": {"victim", "victims"},
    "harassment": {"harassment", "harass", "harassed", "harassing"},
    "stalking": {"stalking", "stalk", "stalked"},
    "extortion": {"extortion", "extort", "extorted"},
    "kidnapping": {"kidnapping", "kidnap", "kidnapped"},
    "robbery": {"robbery", "robberies"},
    "forgery": {"forgery", "forged", "forgeries"},
    "seizure": {"seizure", "seizures", "seize", "seized", "seizing"},
    "detention": {"detention", "detain", "detained", "detaining", "detenu"},
    "discharge": {"discharge", "discharged"},
    "lease": {"lease", "leases", "leased", "lessee", "lessor"},
    "allotment": {"allotment", "allotments", "allottee", "allottees"},
    "encroachment": {"encroachment", "encroachments", "encroach", "encroached"},
    "builder": {"builder", "builders"},
    "apartment": {"apartment", "apartments"},
    "highway": {"highway", "highways"},
    "railway": {"railway", "railways"},
    "airport": {"airport", "airports"},
    "port": {"port", "ports"},
    "tariff": {"tariff", "tariffs"},
    "meter": {"meter", "meters", "metered"},
    "river": {"river", "rivers"},
    "canal": {"canal", "canals"},
    "waste": {"waste", "wastes"},
    "emission": {"emission", "emissions"},
    "effluent": {"effluent", "effluents"},
    "fertilizer": {"fertilizer", "fertilizers", "fertiliser", "fertilisers"},
    "pesticide": {"pesticide", "pesticides"},
    "caste": {"caste", "castes"},
    "tribe": {"tribe", "tribes", "tribal"},
    "minority": {"minority", "minorities"},
    "widow": {"widow", "widows"},
    "minor": {"minor", "minors"},
    "guardian": {"guardian", "guardians", "guardianship"},
    "candidate": {"candidate", "candidates"},
    "constituency": {"constituency", "constituencies"},
    "minister": {"minister", "ministers", "ministry", "ministries"},
    "governor": {"governor", "governors"},
    "writ": {"writ", "writs"},
    "decree": {"decree", "decrees"},
    "judgment": {"judgment", "judgments", "judgement", "judgements"},
    "injunction": {"injunction", "injunctions"},
    "certificate": {"certificate", "certificates"},
    "tender": {"tender", "tenders"},
    "grievance": {"grievance", "grievances"},
    "allowance": {"allowance", "allowances"},
    "scholarship": {"scholarship", "scholarships"},
    "examination": {"examination", "examinations", "exam", "exams"},
    "degree": {"degree", "degrees"},
    "hostel": {"hostel", "hostels"},
    "hotel": {"hotel", "hotels"},
    "restaurant": {"restaurant", "restaurants"},
    "temple": {"temple", "temples"},
    "monument": {"monument", "monuments"},
    "warehouse": {"warehouse", "warehouses", "warehousing"},
    "commodity": {"commodity", "commodities"},
    "derivative": {"derivative", "derivatives"},
    "derivatives": {"derivative", "derivatives"},
    "society": {"society", "societies"},
    "trust": {"trust", "trusts", "trustee", "trustees"},
    "cooperative": {"cooperative", "cooperatives"},
    "visa": {"visa", "visas"},
    "foreigner": {"foreigner", "foreigners"},
    "firearm": {"firearm", "firearms"},
    "explosive": {"explosive", "explosives"},
    "narcotic": {"narcotic", "narcotics"},
    "medicine": {"medicine", "medicines"},
    "vaccine": {"vaccine", "vaccines", "vaccination"},
    "clinic": {"clinic", "clinics", "clinical"},
    "nurse": {"nurse", "nurses", "nursing"},
    "organ": {"organ", "organs"},
    "disability": {"disability", "disabilities", "disabled"},
    "newspaper": {"newspaper", "newspapers"},
    "journalist": {"journalist", "journalists"},
    "publication": {"publication", "publications"},
    "broadcast": {"broadcast", "broadcasts", "broadcasting", "broadcaster", "broadcasters"},
    "computer": {"computer", "computers"},
    "transaction": {"transaction", "transactions"},
    "account": {"account", "accounts", "accounting", "accountant"},
    "investment": {"investment", "investments", "investor", "investors"},
    "fund": {"fund", "funds", "funded", "funding"},
    "scheme": {"scheme", "schemes"},
    "grant": {"grant", "grants", "grantee"},
    "subsidy": {"subsidy", "subsidies"},
    "settlement": {"settlement", "settlements"},
    "regulation": {"regulation", "regulations"},
    "disclosure": {"disclosure", "disclosures"},
    "compliance": {"compliance"},
    "violation": {"violation", "violations", "violate", "violated"},
    "prohibition": {"prohibition", "prohibitions", "prohibit", "prohibited"},
    "abolition": {"abolition", "abolish", "abolished"},
    "acquisition": {"acquisition", "acquisitions", "acquire", "acquired"},
    "transfer": {"transfer", "transfers", "transferred", "transferor", "transferee"},
    "appropriation": {"appropriation", "appropriations"},
    "preservation": {"preservation", "preserve", "preserved"},
    "protection": {"protection", "protect", "protected"},
    "prevention": {"prevention", "prevent", "prevented", "preventive"},
    "welfare": {"welfare"},
    "relief": {"relief", "reliefs"},
    "development": {"development", "developmental"},
    "infrastructure": {"infrastructure"},
    "urban": {"urban", "urbanisation", "urbanization"},
    "rural": {"rural"},
    "village": {"village", "villages"},
    "district": {"district", "districts"},
    "corporation": {"corporation", "corporations"},
    "industry": {"industry", "industries", "industrial"},
    "business": {"business", "businesses"},
    "trade": {"trade", "trades", "trading", "trader", "traders"},
    "commerce": {"commerce", "commercial"},
    "market": {"market", "markets", "marketing"},
    "stock": {"stock", "stocks"},
    "capital": {"capital"},
    "finance": {"finance", "finances", "financial"},
    "currency": {"currency", "currencies"},
    "money": {"money", "moneys", "monies"},
    "sale": {"sale", "sales"},
    "goods": {"goods"},
    "service": {"service", "services"},
    "employment": {"employment", "unemployment"},
    "appointment": {"appointment", "appointments"},
    "officer": {"officer", "officers"},
    "member": {"member", "members", "membership"},
    "authority": {"authority", "authorities"},
    "commission": {"commission", "commissions", "commissioner"},
    "board": {"board", "boards"},
    "council": {"council", "councils"},
    "committee": {"committee", "committees"},
    "institute": {"institute", "institutes", "institution", "institutions"},
    "health": {"health", "healthcare"},
    "security": {"security", "securities"},
    "customer": {"customer", "customers"},
    "resident": {"resident", "residents", "residential"},
    "citizen": {"citizen", "citizens"},
    "electronic": {"electronic", "electronics"},
    "technology": {"technology", "technological"},
    "energy": {"energy"},
    "mineral": {"mineral", "minerals"},
    "sugar": {"sugar", "sugarcane"},
    "textile": {"textile", "textiles"},
    "cotton": {"cotton"},
    "tea": {"tea"},
    "coffee": {"coffee"},
    "rubber": {"rubber"},
    "silk": {"silk"},
    "jute": {"jute"},
    "salt": {"salt"},
    "gold": {"gold"},
    "silver": {"silver"},
    "steel": {"steel"},
    "cement": {"cement"},
    "timber": {"timber"},
    "poultry": {"poultry"},
    "milk": {"milk"},
    "meat": {"meat"},
    "slaughter": {"slaughter", "slaughterhouse"},
    "fire": {"fire", "fires"},
    "bridge": {"bridge", "bridges"},
    "road": {"road", "roads"},
    "street": {"street", "streets"},
    "park": {"park", "parks"},
    "library": {"library", "libraries"},
    "museum": {"museum", "museums"},
    "cinema": {"cinema", "cinemas", "cinematograph"},
    "theatre": {"theatre", "theatres", "theater"},
    "stadium": {"stadium", "stadiums"},
    "sports": {"sport", "sports"},
    "university": {"university", "universities"},
    "research": {"research"},
    "science": {"science", "scientific"},
    "atomic": {"atomic", "nuclear"},
    "defence": {"defence", "defense"},
    "army": {"army"},
    "navy": {"navy", "naval"},
    "airforce": {"airforce"},
    "border": {"border", "borders"},
    "passport": {"passport", "passports"},
}

# Exact phrase aliases for critical Indian civic acronyms written in full in statutes.
PHRASE_ALIASES: dict[str, tuple[str, ...]] = {
    "rti": ("right to information",),
    "fir": ("first information report",),
    "pf": ("provident fund",),
    "rto": ("regional transport",),
    "gst": ("goods and services tax",),
}

# Non-domain / administrative / geographic stopwords excluded when auto-mining Act titles.
ACT_TITLE_STOPWORDS: set[str] = {
    "amendment", "amendments", "amended", "india", "indian", "state", "states",
    "union", "central", "government", "national", "public", "private", "local",
    "general", "special", "certain", "other", "miscellaneous", "various",
    "further", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth",
    "ninth", "tenth", "first", "last", "next", "previous", "new", "old",
    "regulations", "regulation", "rules", "rule", "direction", "directions",
    "circular", "circulars", "notification", "notifications", "master", "order",
    "orders", "guidelines", "guideline", "norms", "norm", "standards", "standard",
    "laws", "code", "adhiniyam", "ordinance", "bill", "statute", "enactment",
    "provisions", "provision", "section", "sections", "chapter", "chapters",
    "schedule", "schedules", "article", "articles", "clause", "clauses",
    "part", "parts", "para", "paras", "item", "items", "list", "annexure",
    "appendix", "form", "forms", "table", "model", "draft", "revised", "updated",
    "modified", "consolidated", "extended", "extension", "validation", "repeal",
    "repealing", "saving", "continuance", "commencement", "application",
    "regarding", "relating", "respect", "matter", "matters", "purpose", "purposes",
    "under", "with", "from", "into", "upon", "over", "about", "above", "below",
    "between", "among", "through", "within", "without", "outside", "inside",
    "before", "after", "during", "until", "upto", "dated", "date", "year",
    "years", "month", "months", "time", "period", "days", "day", "read", "made",
    "issued", "notified", "passed", "given", "taken", "being", "having", "thereof",
    "thereto", "therein", "herein", "hereby", "whereby", "wherein", "such",
    "this", "that", "these", "those", "their", "them", "they", "which", "what",
    "when", "where", "whose", "whom", "shall", "will", "must", "should", "would",
    "could", "might", "also", "only", "more", "most", "some", "each", "every",
    "both", "either", "neither", "none", "many", "much", "very", "well", "same",
    "full", "half", "high", "lower", "small", "large", "major", "minor", "short",
    "long", "open", "free", "good", "best", "true", "real", "base", "basic",
    "main", "chief", "head", "body", "type", "kind", "sort", "mode", "form",
    "rate", "rates", "level", "scale", "limit", "limits", "limited", "unlimited",
    "total", "whole", "entire", "single", "double", "multi", "inter", "intra",
    "non", "sub", "pre", "post", "anti", "semi", "self", "auto", "vice",
    "hindi", "english", "accessible", "pdf", "report", "paper", "consultation",
    "issue", "issues", "power", "powers", "person", "persons", "area", "areas",
    "condition", "conditions", "requirement", "requirements", "obligation",
    "obligations", "classification", "classifications", "procedure", "procedures",
    "proceedings", "proceeding", "conduct", "implementation", "reporting",
    "prudential", "resolution", "establishment", "establishments", "office",
    "offices", "sector", "sectors", "system", "systems", "scheme", "schemes",
    "control", "management", "operation", "operations", "operative", "agency",
    "agencies", "category", "categories", "class", "classes", "group", "groups",
    "grade", "grades", "tier", "phase", "stage", "step", "unit", "units",
    "centre", "center", "zone", "zones", "region", "regions", "regional",
    "territory", "territories", "division", "divisions", "branch", "branches",
    "department", "departments", "ministry", "ministries", "secretariat",
    "commission", "board", "council", "authority", "authorities", "committee",
    "institution", "institutions", "organisation", "organization", "body",
    "bodies", "entity", "entities", "enterprise", "enterprises",
    # Months
    "january", "february", "march", "april", "june", "july", "august",
    "september", "october", "november", "december",
    # Indian states, UTs, and major historical presidency names
    "andhra", "arunachal", "assam", "bihar", "chhattisgarh", "goa", "gujarat",
    "haryana", "himachal", "jharkhand", "karnataka", "kerala", "madhya",
    "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland", "odisha",
    "orissa", "punjab", "rajasthan", "sikkim", "tamil", "nadu", "telangana",
    "tripura", "uttar", "uttarakhand", "uttaranchal", "west", "bengal",
    "pradesh", "delhi", "jammu", "kashmir", "ladakh", "chandigarh",
    "puducherry", "pondicherry", "andaman", "nicobar", "islands", "dadra",
    "nagar", "haveli", "daman", "lakshadweep", "bombay", "madras", "calcutta",
    "mysore", "travancore", "cochin", "hyderabad", "saurashtra", "vidarbha",
    "mumbai", "chennai", "kolkata", "bengaluru", "bangalore", "lucknow",
    "jaipur", "patna", "bhopal", "ahmedabad", "pune", "nagpur", "surat",
    "kanpur", "indore", "kochi", "guwahati", "shimla", "dehradun", "ranchi",
    "raipur", "panaji", "imphal", "shillong", "aizawl", "kohima", "agartala",
    "gangtok", "itanagar", "dispur", "bhubaneswar", "amaravati", "thiruvananthapuram",
    "reserve", "irda", "ibbi", "nclt", "dgft", "cbic", "cpcb", "moefcc",
    "right", "rights", "duty", "duties", "law", "act", "acts",
}


def write_minified_json(path: Path, data: Any) -> int:
    """Write deterministic minified UTF-8 JSON and return byte length."""
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return len(payload)


def write_deterministic_gzip_json(path: Path, data: Any) -> tuple[int, int]:
    """Write deterministic (mtime=0) level-9 gzipped minified UTF-8 JSON."""
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(raw)
    gz_bytes = buf.getvalue()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gz_bytes)
    return len(raw), len(gz_bytes)


def extract_jurisdictions(app_builder_path: Path) -> list[dict[str, str]]:
    """Safely extract the JURISDICTIONS list literal from tools/build_citizen_app.py via AST."""
    src = app_builder_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(app_builder_path))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "JURISDICTIONS":
                    value = ast.literal_eval(node.value)
                    if not isinstance(value, list):
                        raise ValueError("JURISDICTIONS is not a list")
                    return value
    raise RuntimeError(f"Could not find JURISDICTIONS assignment in {app_builder_path}")


def build_static_citizen_data() -> dict[str, int]:
    """Export minified rules.json, repealed.json, and jurisdictions.json under docs/data/."""
    rules_data = json.loads(RULES_SRC.read_text(encoding="utf-8"))
    rules_list = rules_data.get("rules", [])
    if len(rules_list) != 58:
        raise AssertionError(f"Expected 58 verified rules, got {len(rules_list)}")
    rules_bytes = write_minified_json(RULES_OUT, rules_data)

    repealed_data = json.loads(REPEALED_SRC.read_text(encoding="utf-8"))
    repealed_list = repealed_data.get("entries", [])
    if len(repealed_list) != 45:
        raise AssertionError(f"Expected 45 repealed entries, got {len(repealed_list)}")
    repealed_bytes = write_minified_json(REPEALED_OUT, repealed_data)

    jurisdictions = extract_jurisdictions(APP_BUILDER_SRC)
    if len(jurisdictions) != 37:
        raise AssertionError(f"Expected 37 jurisdictions, got {len(jurisdictions)}")
    expected_keys = {"code", "name", "tier", "rti_portal", "acb", "rtps"}
    tiers = collections.Counter()
    for j in jurisdictions:
        if set(j.keys()) != expected_keys:
            raise AssertionError(f"Unexpected jurisdiction keys for {j.get('code')}: {set(j.keys())}")
        tiers[j["tier"]] += 1
    if tiers["Central"] != 1 or tiers["State"] != 28 or tiers["Union Territory"] != 8:
        raise AssertionError(f"Unexpected jurisdiction tier breakdown: {dict(tiers)}")
    juris_bytes = write_minified_json(JURISDICTIONS_OUT, jurisdictions)

    return {
        "rules_count": len(rules_list),
        "rules_bytes": rules_bytes,
        "repealed_count": len(repealed_list),
        "repealed_bytes": repealed_bytes,
        "jurisdictions_count": len(jurisdictions),
        "jurisdictions_bytes": juris_bytes,
    }


def _dedupe_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for it in items:
        k = it.strip().lower()
        if k and k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _simple_plural_forms(word: str) -> set[str]:
    """Generate conservative English plural variants for auto-mined domain nouns."""
    forms = {word}
    if len(word) < 4:
        return forms
    if word.endswith("y") and len(word) >= 5 and word[-2] not in "aeiou":
        forms.add(word[:-1] + "ies")
    elif word.endswith(("s", "x", "z", "ch", "sh")):
        forms.add(word + "es")
    else:
        forms.add(word + "s")
    if word.endswith("ies") and len(word) >= 6:
        forms.add(word[:-3] + "y")
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")) and len(word) >= 5:
        forms.add(word[:-1])
    return forms


def build_global_index() -> dict[str, Any]:
    """Scan manifest + all 50 shards and build docs/data/global-index.json.gz."""
    t0 = time.time()
    manifest_bytes = MANIFEST_PATH.read_bytes()
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    manifest_shards = manifest["shards"]
    if len(manifest_shards) != 50:
        raise AssertionError(f"Expected 50 shards in manifest.json, got {len(manifest_shards)}")

    # Compute deterministic 12-char version hash over manifest.json + all 50 shard file hashes.
    ver_hasher = hashlib.sha256()
    ver_hasher.update(hashlib.sha256(manifest_bytes).hexdigest().encode("ascii"))
    ver_hasher.update(b"\n")

    # Pass 1: Load shard files, hash bytes, collect acts & act-title vocabulary.
    shard_summaries: list[dict[str, Any]] = []
    acts_index: list[list[Any]] = []
    act_title_word_counts: collections.Counter[str] = collections.Counter()
    loaded_shards: list[tuple[int, list[str], list[list[Any]]]] = []

    sum_binding = 0
    sum_advisory = 0
    sum_all = 0

    for sidx, sh in enumerate(manifest_shards):
        shard_path = DOCS_DIR / sh["file"]
        gz_raw = shard_path.read_bytes()
        shard_sha = hashlib.sha256(gz_raw).hexdigest()
        ver_hasher.update(f"{sh['slug']}:{shard_sha}\n".encode("ascii"))

        shard_data = json.loads(gzip.decompress(gz_raw).decode("utf-8"))
        acts: list[str] = shard_data["acts"]
        rows: list[list[Any]] = shard_data["rows"]

        norm_count = len(rows)
        if norm_count != sh["norms"]:
            raise AssertionError(
                f"Shard {sh['slug']} norm count mismatch: manifest={sh['norms']} actual={norm_count}"
            )
        if sh["binding"]:
            sum_binding += norm_count
        else:
            sum_advisory += norm_count
        sum_all += norm_count

        shard_summaries.append(
            {
                "slug": sh["slug"],
                "label": sh["label"],
                "tier": sh["tier"],
                "binding": bool(sh["binding"]),
                "sections": int(sh["sections"]),
                "norms": int(sh["norms"]),
                "bytes_gz": int(len(gz_raw)),
                "file": sh["file"],
            }
        )

        # Count norms per act within this shard and sort acts alphabetically for better gzip compression.
        act_norm_counts = collections.Counter(r[0] for r in rows)
        shard_acts_entries: list[list[Any]] = []
        for aidx, title in enumerate(acts):
            shard_acts_entries.append([sidx, title, int(act_norm_counts[aidx])])
            for w in set(RE_WORD.findall(title.lower())):
                if len(w) >= 4 and w not in ACT_TITLE_STOPWORDS:
                    act_title_word_counts[w] += 1
        shard_acts_entries.sort(key=lambda item: item[1].lower())
        acts_index.extend(shard_acts_entries)

        loaded_shards.append((sidx, [a.lower() for a in acts], rows))

    if sum_binding != manifest["total_binding"] or sum_all != manifest["total_all"]:
        raise AssertionError(
            f"Totals mismatch: binding={sum_binding}/{manifest['total_binding']}, "
            f"all={sum_all}/{manifest['total_all']}"
        )

    version = ver_hasher.hexdigest()[:12]

    # Build final keyword vocabulary: curated high-signal keywords + top frequent 4+ letter
    # meaningful domain nouns from Act titles up to TARGET_KEYWORD_COUNT.
    keywords_vocab = _dedupe_preserve(CURATED_KEYWORDS)
    vocab_set = set(keywords_vocab)
    # Track already-covered token forms so we don't duplicate singular/plural near-duplicates
    # during auto-mining of Act titles.
    covered_tokens: set[str] = set()
    for kw in keywords_vocab:
        covered_tokens.add(kw)
        covered_tokens.update(KEYWORD_TOKEN_EXPANSIONS.get(kw, set()))

    for word, _freq in act_title_word_counts.most_common():
        if len(keywords_vocab) >= TARGET_KEYWORD_COUNT:
            break
        if word in vocab_set or word in covered_tokens or word in ACT_TITLE_STOPWORDS:
            continue
        keywords_vocab.append(word)
        vocab_set.add(word)
        covered_tokens.update(_simple_plural_forms(word))

    # Build reverse token -> list[keyword] lookup table for fast O(tokens_per_row) indexing.
    token_to_kws: dict[str, list[str]] = collections.defaultdict(list)
    for kw in keywords_vocab:
        forms = KEYWORD_TOKEN_EXPANSIONS.get(kw)
        if forms is None:
            forms = _simple_plural_forms(kw)
        for tok in forms:
            token_to_kws[tok].append(kw)
    watched_tokens = set(token_to_kws.keys())

    # Pass 2: Scan every row across all 50 shards and count per-shard keyword matches.
    kw_shard_counts: dict[str, list[list[int]]] = {kw: [] for kw in keywords_vocab}

    for sidx, acts_lower, rows in loaded_shards:
        # Pre-compute matched keywords for each Act title in this shard so we don't re-tokenize
        # the same Act title hundreds of times.
        act_kw_sets: list[set[str]] = []
        for title_l in acts_lower:
            matched: set[str] = set()
            for tok in watched_tokens.intersection(RE_WORD.findall(title_l)):
                matched.update(token_to_kws[tok])
            for kw, phrases in PHRASE_ALIASES.items():
                if kw not in matched:
                    for ph in phrases:
                        if ph in title_l:
                            matched.add(kw)
                            break
            act_kw_sets.append(matched)

        shard_kw_counter: collections.Counter[str] = collections.Counter()
        for r in rows:
            matched_kws = set(act_kw_sets[r[0]])
            # Row text fields searched by frontend: sec_num (r[1]), who (r[4]), what (r[5]), quote (r[6])
            body_l = f"{r[4]} {r[5]} {r[6]}".lower()
            row_tokens = set(RE_WORD.findall(body_l))
            for tok in row_tokens & watched_tokens:
                matched_kws.update(token_to_kws[tok])
            for kw, phrases in PHRASE_ALIASES.items():
                if kw not in matched_kws:
                    for ph in phrases:
                        if ph in body_l:
                            matched_kws.add(kw)
                            break
            for kw in matched_kws:
                shard_kw_counter[kw] += 1

        for kw, cnt in shard_kw_counter.items():
            if cnt > 0:
                kw_shard_counts[kw].append([sidx, int(cnt)])

    # Keep only keywords with >= 1 match, sort shards by (-matchCount, shardIdx), cap at TOP_SHARDS_PER_KEYWORD.
    keywords_final: dict[str, list[list[int]]] = {}
    dropped_empty: list[str] = []
    for kw in sorted(keywords_vocab):
        postings = kw_shard_counts[kw]
        if not postings:
            dropped_empty.append(kw)
            continue
        postings.sort(key=lambda pair: (-pair[1], pair[0]))
        keywords_final[kw] = postings[:TOP_SHARDS_PER_KEYWORD]

    index_payload = {
        "version": version,
        "total_binding": int(sum_binding),
        "total_advisory": int(sum_advisory),
        "total_all": int(sum_all),
        "kinds": manifest["kinds"],
        "shards": shard_summaries,
        "acts": acts_index,
        "keywords": keywords_final,
    }

    raw_bytes, gz_bytes = write_deterministic_gzip_json(GLOBAL_INDEX_OUT, index_payload)
    elapsed = time.time() - t0
    return {
        "version": version,
        "total_binding": sum_binding,
        "total_advisory": sum_advisory,
        "total_all": sum_all,
        "shards_count": len(shard_summaries),
        "acts_count": len(acts_index),
        "keywords_count": len(keywords_final),
        "dropped_empty": dropped_empty,
        "raw_bytes": raw_bytes,
        "gz_bytes": gz_bytes,
        "elapsed_s": elapsed,
        "keywords_sample": {
            k: keywords_final.get(k, [])[:5]
            for k in ("arrest", "passport", "loan", "rent", "bribe", "rti", "gst", "license")
        },
    }


def main() -> None:
    citizen_stats = build_static_citizen_data()
    print(
        f"[1/2] Exported static citizen data: "
        f"rules.json ({citizen_stats['rules_count']} rules, {citizen_stats['rules_bytes']:,} B), "
        f"repealed.json ({citizen_stats['repealed_count']} entries, {citizen_stats['repealed_bytes']:,} B), "
        f"jurisdictions.json ({citizen_stats['jurisdictions_count']} jurisdictions, {citizen_stats['jurisdictions_bytes']:,} B)."
    )

    idx_stats = build_global_index()
    print(
        f"[2/2] Built {GLOBAL_INDEX_OUT.relative_to(ROOT)} in {idx_stats['elapsed_s']:.2f}s — "
        f"version={idx_stats['version']}, "
        f"{idx_stats['shards_count']} shards, "
        f"{idx_stats['acts_count']:,} acts, "
        f"{idx_stats['keywords_count']} keywords, "
        f"{idx_stats['total_binding']:,} binding / {idx_stats['total_all']:,} total norms, "
        f"raw={idx_stats['raw_bytes']:,} B, gz={idx_stats['gz_bytes']:,} B ({idx_stats['gz_bytes'] / 1024:.1f} KB)."
    )
    if idx_stats["dropped_empty"]:
        print(f"      Dropped {len(idx_stats['dropped_empty'])} zero-hit keywords: {idx_stats['dropped_empty']}")
    for kw, top in idx_stats["keywords_sample"].items():
        print(f"      kw[{kw!r}] top-5: {top}")


if __name__ == "__main__":
    main()
