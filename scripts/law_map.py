"""Draws docs/law-map.svg: how much verified law the app knows, topic by topic.

Green = a fact checked against official text and used in answers.
Gold = a point found but NOT yet verified; the app never uses it and says so.
Red = a topic not covered yet; the app tells the user and points to Legal Aid.
Regenerate with:  python scripts/law_map.py
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "backend"))
import factsload  # noqa: E402
import treemap as T  # noqa: E402

TOPICS = {
    "employment_peninsular.md": "Work: Peninsular and Labuan", "sabah_labour.md": "Work: Sabah", "sarawak_labour.md": "Work: Sarawak",
    "epf_socso.md": "EPF and SOCSO", "gig_workers.md": "Gig workers", "tenancy.md": "Renting", "consumer.md": "Consumer",
    "domestic_violence.md": "Family violence", "housing.md": "Buying a home", "strata.md": "Strata living", "traffic.md": "Traffic and summonses", "police.md": "Arrest and detention", "land_sabah_sarawak.md": "Land and native rights",
    "scams.md": "Online scams", "moneylenders.md": "Moneylenders and Ah Long", "small_claims.md": "Small claims", "child_act.md": "Children (Child Act)", "online_safety.md": "Online safety", "migrant_workers.md": "Migrant workers", "insurance.md": "Insurance disputes", "neighbours.md": "Neighbour disputes", "inheritance.md": "Inheritance (non-Muslims)", "jpj_aes.md": "JPJ and camera notices", "land_peninsular.md": "Peninsular land (caveats, acquisition)", "orang_asli_land.md": "Orang Asli land", "islamic_family.md": "Islamic family law (Federal Territories)", "hire_purchase.md": "Hire purchase and repossession", "legal_aid.md": "Legal aid (JBG)", "defamation.md": "Defamation (civil)", "contracts.md": "Contracts (Contracts Act)", "limitation.md": "Time limits to sue (Limitation Act)", "sale_of_goods.md": "Sale of goods (Peninsular)", "divorce_non_muslim.md": "Divorce for non-Muslims", "maintenance_non_muslim.md": "Maintenance of wife and children", "guardianship.md": "Guardianship and custody of children", "trade_unions.md": "Trade unions and strikes", "industrial_relations_unions.md": "Union rights and recognition", "business_registration.md": "Registering a business", "probate_administration.md": "Probate and letters of administration", "osha.md": "Safety and health at work", "partnership.md": "Partnerships", "societies.md": "Societies and associations", "immigration.md": "Immigration status and removal", "pawnbrokers.md": "Pawnshops and pledges", "government_proceedings.md": "Suing the Government", "civil_law.md": "Death claims, shared fault and frustrated contracts", "births_deaths.md": "Registering births and deaths", "public_authorities.md": "Time limit for suing public bodies", "adoption.md": "Adopting a child", "legitimacy.md": "Legitimacy of children born out of wedlock", "specific_relief.md": "Court orders: enforce, cancel, injunction", "anti_trafficking.md": "Human trafficking and migrant smuggling", "computer_crimes.md": "Hacking and computer misuse", "food_act.md": "Food safety and labelling", "private_healthcare.md": "Private hospitals and clinics", "street_drainage_building.md": "Unauthorised buildings and council orders", "local_government.md": "Local councils, licences and by-laws", "child_employment.md": "Work by children and young persons", "pensions.md": "Government pensions", "bills_of_exchange.md": "Cheques and promissory notes", "statutory_declarations.md": "Statutory declarations (SD)", "legal_profession.md": "Lawyers: complaints and bills", "oaths.md": "Oaths and affirmations", "notaries.md": "Notaries public", "public_order.md": "Public order powers", "arms.md": "Firearms and imitation arms", "trustees_incorporation.md": "Incorporated trustees (societies, temples)", "child_care_centres.md": "Child care centres (taska)", "small_estates.md": "Small estates hearing", "courts_judicature.md": "Appeals and open courts", "patents.md": "Patents and inventions", "dangerous_drugs.md": "Dangerous drugs: arrest and rights", "registration_adoptions.md": "Registering a de facto adoption", "government_contracts.md": "Contracts with the Government", "commissions_enquiry.md": "Commissions of enquiry (witnesses)", "debtors_act.md": "Judgment debts and civil prison", "destitute_persons.md": "Homelessness and welfare homes", "presumption_survivorship.md": "Deaths together: who survived", "human_tissues.md": "Organ donation after death", "town_planning.md": "Planning permission", "street_collections.md": "Street and door-to-door collections", "lotteries.md": "Raffles and charity lotteries", "drug_dependants.md": "Drug dependants: treatment", "medicines_advertisement.md": "Medicine advertisements", "trade_marks.md": "Trade marks", "control_of_supplies.md": "Control of supplies", "extraterritorial_offences.md": "Offences committed abroad", "national_language.md": "National language", "housing_developers.md": "Housing developers", "passports_act.md": "Passports Act", "animals_dogs.md": "Dogs and animals", "fire_services.md": "Fire safety", "poisons.md": "Poisons", "election_offences.md": "Election offences", "sedition.md": "Sedition Act", "official_secrets.md": "Official secrets", "customs_travellers.md": "Customs and travellers", "private_employment_agencies.md": "Employment agencies", "electronic_commerce.md": "Electronic commerce", "workers_housing.md": "Workers housing", "communications_multimedia.md": "Telecom and online messages", "minor_offences.md": "Minor offences", "mental_health.md": "Mental health", "education.md": "Schools and education", "distress.md": "Distress for rent", "prevention_of_crime.md": "Prevention of Crime Act", "cooperatives.md": "Co-operative societies", "prisons.md": "Prisons and prisoners", "gaming_houses.md": "Gambling and gaming houses", "offensive_weapons.md": "Offensive weapons", "betting.md": "Betting", "criminal_records.md": "Criminal records", "electricity.md": "Electricity supply", "water_supply.md": "Water supply", "powers_of_attorney.md": "Powers of attorney", "land_conservation.md": "Hill land and erosion", "employment_restriction.md": "Employment permits (non-citizens)", "weekly_holidays.md": "Weekly rest day for shop workers", "national_parks.md": "National Parks", "civil_defence.md": "Civil defence", "police_act.md": "Police powers on roads and curfews", "explosives.md": "Fireworks and explosives", "student_discipline.md": "Student discipline", "national_emblems.md": "Foreign emblems", "tourism_vehicles.md": "Tour buses and rental cars", "arbitration.md": "Arbitration", "kidnapping.md": "Kidnapping for ransom", "film_censorship.md": "Film censorship", "printing_presses.md": "Printing presses and publications", "child_witness.md": "Children as court witnesses", "measurement_units.md": "Metric units and time", "solid_waste.md": "Solid waste and rubbish", "foreign_judgments.md": "Foreign judgments", "counsellors.md": "Counsellors", "kl_hotels.md": "Hotels in Kuala Lumpur", "military_manoeuvres.md": "Military manoeuvres", "protected_areas.md": "Protected areas and places", "aviation_offences.md": "Aviation offences", "sale_of_drugs.md": "Selling medicines", "fisheries.md": "Fishing and marine parks", "registration_of_guests.md": "Registration of hotel guests", "unclaimed_moneys.md": "Unclaimed moneys", "maintenance_enforcement.md": "Enforcing maintenance orders", "plant_quarantine.md": "Plant pests and quarantine", "martial_arts.md": "Martial arts clubs", "criminal_justice_1953.md": "Forms of imprisonment", "library_deposit.md": "Legal deposit of publications", "quranic_texts.md": "Printing of Qur'anic texts", "interpretation.md": "Counting days and ages in law", "stamp_duty.md": "Stamp duty", "veterinary_surgeons.md": "Vets", "engineers.md": "Engineers", "married_women.md": "Married women (property)", "national_registration.md": "National registration (MyKad)", "private_agencies.md": "Security guards and investigators", "witness_intimidation.md": "Witness intimidation", "second_hand_dealers.md": "Second-hand dealers", "railways.md": "Train travel", "suhakam.md": "Human rights complaints (SUHAKAM)", "franchise.md": "Franchises", "infectious_diseases.md": "Infectious disease control", "estate_agents.md": "Property agents", "dd_special_measures.md": "Drug preventive detention", "drainage_works.md": "Farm drainage areas", "national_anthem.md": "National Anthem", "statistics_act.md": "Statistics and surveys", "federal_road_tolls.md": "Federal road tolls", "innkeepers.md": "Hotel guests' goods", "indecent_advertisements.md": "Indecent advertisements", "bills_of_sale.md": "Bills of sale", "penal_code_fraud_defamation.md": "Cheating, breach of trust, criminal defamation", "pdpa.md": "Personal data (PDPA)", "sexual_harassment.md": "Sexual harassment",
}
NOT_COVERED = ["Neighbour civil claims (private nuisance)", "Islamic inheritance (faraid) and state Islamic family enactments",
               "Other Peninsular land (strata, Malay reservation, forfeiture)",
               "Police powers beyond 24 hours", "Employment Insurance System"]
_NOTE = re.compile(r"\n## Not yet verified.*?(?=\n## |\Z)", re.S | re.I)


def short(text, n=110):
    text = re.sub(r"\s+", " ", text)
    return text if len(text) <= n else text[: n - 1] + "…"


def unverified_items(path):
    with open(path, encoding="utf-8") as f:
        block = _NOTE.search("\n" + f.read())
    return [short(re.sub(r"^- ", "", ln)) for ln in (block.group(0).splitlines() if block else []) if ln.startswith("- ")]


def build():
    index = factsload.load_index()
    areas, verified, pending = [], 0, 0
    for path in sorted(glob.glob(os.path.join(ROOT, "backend", "facts", "*.md"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            body = f.read()
        if name not in TOPICS:
            heading = re.match(r"#\s*(.+?)(?:\s+-\s+verified entries only)?\s*$", body.splitlines()[0]) if body.strip() else None
            if not heading or not any(re.match(r"- \[[A-Z]+-\d+\]", ln) for ln in body.splitlines()):
                continue  # not a verified-facts file
            topic = heading.group(1)
        else:
            topic = TOPICS[name]
        ids = re.findall(r"^- \[([A-Z]+-\d+)\]", body, re.M)
        cells = [("verified", f"{fid}: {short(index[fid]['text'])}") for fid in ids if fid in index]
        todo = [("partial", "Not verified yet, never used: " + t) for t in unverified_items(path)]
        verified += len(cells)
        pending += len(todo)
        areas.append((topic, cells + todo))
    areas.append(("Not covered yet", [("todo", t) for t in NOT_COVERED]))
    body, height = T.draw_areas(areas, 1000)
    legend = [(T.COLOURS["verified"], f"Verified fact: {verified}"), (T.COLOURS["partial"], f"Found, not yet verified: {pending}"),
              (T.COLOURS["todo"], f"Not covered: {len(NOT_COVERED)}")]
    title = f"{verified} verified legal facts across {len(areas) - 1} topics"
    sub = "Every green square was checked against official text and has a source link.."
    return T.svg_page(title, sub, legend, body, 1000, height)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "law-map.svg"), "w", encoding="utf-8") as f:
        f.write(build())
    print("wrote docs/law-map.svg")
