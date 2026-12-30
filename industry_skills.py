"""Skills to look for outside IT, by industry. Each name maps to a pattern."""

SHARED = {
    "Excel": "(?-i:Excel)|spreadsheets?", "Google Sheets": "google sheets", "PowerPoint": "powerpoint|google slides",
    "SQL": "sql", "Tableau": "tableau", "Power BI": "power ?bi", "Looker": "(?-i:Looker)", "Salesforce": "(?-i:Salesforce|SFDC)",
    "Project management": "project management", "Presentations": "presentation skills|presentations?",
    "Budgeting": "budgets?|budgeting", "Forecasting": "forecast(?:s|ing)?", "Data analysis": "data analysis|analytics",
    "Vendor management": "vendor (?:management|relationships?)|managing vendors", "AI tools": "ai tools|chatgpt|claude|generative ai",
    "Spanish": "spanish|bilingual", "Notion": "(?-i:Notion)", "Asana": "asana", "Jira": "jira",
}
SALES = {
    "HubSpot": "hubspot", "Outreach": "(?-i:Outreach\\.io|Outreach(?=,| and| or))", "Salesloft": "salesloft", "Gong": "(?-i:Gong)",
    "LinkedIn Sales Navigator": "sales navigator", "ZoomInfo": "zoominfo", "Cold calling": "cold[- ]call(?:s|ing)?",
    "Prospecting": "prospect(?:s|ing)?", "Pipeline management": "pipeline", "Quota": "quotas?", "Closing": "clos(?:e|ing) (?:deals|business|new)|full[- ]cycle",
    "Negotiation": "negotiat(?:e|ion|ing|ions)", "Account management": "account management", "Lead generation": "lead gen(?:eration)?|generate leads",
    "Demos": "demos?|demonstrations?", "MEDDIC": "meddp?icc?", "SaaS": "saas", "Enterprise sales": "enterprise (?:sales|accounts?|customers?)",
    "Channel partners": "channel (?:partners?|sales)|resellers?", "Contracts": "contracts?", "Renewals": "renewals?", "Upselling": "up-?sell(?:s|ing)?|cross-?sell(?:s|ing)?|expansion",
    "Customer success": "customer success", "Onboarding": "onboarding", "Territory planning": "territor(?:y|ies)", "RFPs": "(?-i:RFPs?)",
}
MARKETING = {
    "HubSpot": "hubspot", "Marketo": "marketo", "Google Analytics": "google analytics|ga4", "Google Ads": "google ads|adwords", "Meta Ads": "meta ads|facebook ads",
    "SEO": "(?-i:SEO)", "SEM": "(?-i:SEM)|paid search", "Paid media": "paid (?:media|social|acquisition)|performance marketing", "Email marketing": "email (?:marketing|campaigns?)|lifecycle",
    "Social media": "social media", "Content marketing": "content (?:marketing|strategy|creation)", "Copywriting": "copywriting|copy writing|writing skills",
    "Product marketing": "product marketing", "Go-to-market": "go[- ]to[- ]market|(?-i:GTM)", "Brand strategy": "brand (?:strategy|identity|marketing)", "Messaging and positioning": "positioning|messaging",
    "Campaign management": "campaigns?", "Events": "events?|trade ?shows?|webinars?", "Demand generation": "demand gen(?:eration)?", "A/B testing": "a/b test(?:s|ing)?|experimentation",
    "Market research": "market research|competitive (?:analysis|intelligence)", "Public relations": "public relations|media relations|press", "Influencer marketing": "influencers?",
    "Figma": "figma", "Canva": "canva", "Adobe Creative Suite": "adobe|photoshop|illustrator|indesign", "Video production": "video (?:production|editing)|premiere|after effects", "WordPress": "wordpress",
}
FINANCE = {
    "CPA": "(?-i:CPA)|certified public accountant", "CFA": "(?-i:CFA)", "GAAP": "(?:us )?gaap", "IFRS": "ifrs", "SOX": "(?-i:SOX)|sarbanes", "Month-end close": "month[- ]end|(?:monthly|financial|accounting) close|close process",
    "Reconciliations": "reconcil(?:e|iation|iations|ing)", "Journal entries": "journal entr(?:y|ies)", "General ledger": "general ledger|(?-i:GL)", "Accounts payable": "accounts payable|(?-i:A/?P)(?= |,)",
    "Accounts receivable": "accounts receivable|(?-i:A/?R)(?= |,)|collections", "Payroll": "payroll", "Billing": "billing|invoic(?:e|es|ing)", "Tax": "tax(?:es|ation)?", "Audit": "audits?|auditing|auditors?",
    "Internal controls": "internal controls?", "Financial modeling": "financial model(?:s|ing)?|modeling", "FP&A": "fp&a|financial planning", "Financial reporting": "financial (?:reporting|statements?)", "Variance analysis": "variance",
    "Revenue recognition": "revenue recognition|asc 606", "Cost accounting": "cost accounting|inventory accounting", "Treasury": "treasury|cash management", "Big 4": "big (?:4|four)|public accounting",
    "NetSuite": "netsuite", "QuickBooks": "quickbooks", "SAP": "(?-i:SAP)", "Oracle": "(?-i:Oracle)", "Workday": "(?-i:Workday)", "Coupa": "coupa", "Anaplan": "anaplan", "AML/KYC": "(?-i:AML|KYC)|anti-money", "Equity accounting": "equity (?:accounting|compensation)|stock-based",
}
HR = {
    "SHRM": "shrm", "PHR": "(?-i:S?PHR)", "Workday": "(?-i:Workday)", "BambooHR": "bamboohr", "ADP": "(?-i:ADP)", "Rippling": "(?-i:Rippling)", "Greenhouse": "(?-i:Greenhouse)", "Lever": "(?-i:Lever)(?=,| or| and)", "LinkedIn Recruiter": "linkedin recruiter",
    "HRIS": "(?-i:HRIS)|hr systems?", "Full-cycle recruiting": "full[- ](?:cycle|life ?cycle)|end-to-end recruit\\w*", "Sourcing": "sourcing", "Interviewing": "interview(?:s|ing)?", "Scheduling": "scheduling",
    "Employee relations": "employee relations", "Performance management": "performance (?:management|reviews?)", "Benefits administration": "benefits? (?:administration|programs?|enrollment)|open enrollment",
    "Compensation": "compensation (?:planning|analysis|structures?|programs?|strategy)|total rewards", "Payroll": "payroll", "Employment law": "employment (?:law|laws|regulations)|labor laws?|(?-i:FMLA|FLSA|EEOC?)",
    "Onboarding": "onboarding", "Offboarding": "offboarding", "Training": "training|learning and development|(?-i:L&D)", "Coaching": "coach(?:ing)?", "Change management": "change management", "Workforce planning": "workforce planning|headcount",
    "Organizational design": "org(?:anizational)? design", "Talent acquisition": "talent acquisition", "Leave administration": "leaves? (?:administration|of absence|management)", "Immigration": "immigration|visas?", "Investigations": "investigations?", "Employer branding": "employer brand(?:ing)?",
}
# Certifications and licenses. These also show on their own line, because many jobs require them.
HEALTH_LICENSES = {
    "CSFA": "(?-i:CSFA)|certified surgical first assist(?:ant)?", "CSA": "(?-i:CSA)|certified surgical assistant",
    "SA-C": "(?-i:SA-C|SAC)|surgical assistant[- ]certified", "CST": "(?-i:CST)|certified surgical tech(?:nologist|nician)?",
    "TS-C": "(?-i:TS-C)|nationally certified surgical tech\\w*", "RNFA": "(?-i:C?RNFA)|registered nurse first assistant", "CNOR": "(?-i:CNOR)",
    "CRCST": "(?-i:CRCST|CSPDT|CBSPD)|sterile processing cert\\w*", "RN": "(?-i:RN)|registered nurse", "LPN": "(?-i:LPN|LVN)|licensed (?:practical|vocational) nurse",
    "CNA": "(?-i:CNA|GNA)|certified nursing assistant", "CMA/RMA": "(?-i:CMA|RMA|CCMA)|certified medical assistant", "NP": "(?-i:NP|CRNP|APRN)|nurse practitioner",
    "BLS": "(?-i:BLS|CPR)|basic life support", "ACLS": "(?-i:ACLS)|advanced cardiac life support", "PALS": "(?-i:PALS)|pediatric advanced life support",
    "ARRT": "(?-i:ARRT)", "Phlebotomy certification": "(?-i:CPT|PBT)|phlebotomy cert\\w*", "Dental radiology": "(?:dental )?radiology (?:license|certificat\\w*)",
    "LCSW": "(?-i:LCSW-?C?|LICSW)|licensed clinical social worker", "LPC/LMHC": "(?-i:LPC|LCPC|LMHC|LMFT)", "BCBA": "(?-i:BCBA)", "RBT": "(?-i:RBT)|registered behavior technician",
    "PT license": "licensed physical therapist", "CPC": "(?-i:CPC|CCS)|certified (?:professional )?coder", "Driver's license": "driver.?s licen[cs]e",
}
HEALTH = {
    "First assisting": "first assist(?:ing|s|ant)?|assist(?:s|ing)? (?:the )?surgeons?", "Sterile technique": "steril(?:e|ity) (?:technique|field)|aseptic", "Scrubbing": "scrub(?:s|bing)?",
    "Suturing": "sutur(?:e|es|ing)|wound closure|closing incisions?", "Retraction": "retract(?:ion|ing|ors?)", "Hemostasis": "hemostasis|cauter\\w*", "Patient positioning": "position(?:s|ing)? (?:the )?patients?|patient positioning",
    "Instrument counts": "(?:sponge|instrument|needle|sharps)[^.]{0,30}counts?|counts? (?:sponges|instruments|needles)", "Vein harvesting": "vein harvest\\w*|(?-i:EVH)",
    "Robotic surgery": "robot(?:ic|ics)?|da ?vinci(?! ?resolve)", "Laparoscopic": "laparoscop\\w*", "Orthopedics": "orthop(?:a)?edic\\w*", "Cardiovascular": "cardio(?:vascular|thoracic)|(?-i:CVOR)|cardiac",
    "Neurosurgery and spine": "neurosurg\\w*|spine", "General surgery": "general surgery", "OB/GYN": "ob/?gyn|gynecolog\\w*|labor (?:and|&) delivery", "Plastics": "plastic surgery|plastics", "Oral surgery": "oral (?:surg\\w*|(?:and|&) maxillofacial)|(?-i:OMFS)",
    "Ophthalmology": "ophthalm\\w*|cataract", "Sterile processing": "sterile processing|steriliz\\w*|autoclav\\w*|decontaminat\\w*", "Operating room": "operating rooms?|(?-i:\\bOR\\b(?= (?:staff|team|experience|setting|environment)))",
    "Ambulatory surgery": "ambulatory surg\\w*|(?-i:ASC)|surgery centers?", "PACU": "(?-i:PACU)|post[- ]anesthesia", "ICU": "(?-i:ICU)|critical care|intensive care", "Emergency": "emergency (?:room|department)|(?-i:\\bED\\b)",
    "Med-surg": "med(?:ical)?[-/ ]?surg(?:ical)?", "Telemetry": "telemetry", "Pediatrics": "pediatric\\w*", "Geriatrics": "geriatric\\w*|elder care", "Home health": "home health|home care", "Vital signs": "vital signs?|vitals",
    "Phlebotomy": "phlebotom\\w*|venipuncture|blood draws?", "Injections": "injections?", "EKG": "(?-i:EKG|ECG)s?", "Medication administration": "medication administration|administer(?:s|ing)? medications?", "IV therapy": "(?-i:IV) (?:therapy|insertion|starts?|infusion)|intravenous",
    "Patient education": "patient education|educat(?:e|es|ing) patients", "Triage": "triag(?:e|es|ing)", "Epic": "(?-i:Epic)", "Cerner": "(?-i:Cerner)", "Electronic health records": "electronic (?:health|medical) records?|(?-i:EHR|EMR)",
    "HIPAA": "(?-i:HIPAA)", "Medical terminology": "medical terminology", "Infection control": "infection (?:control|prevention)", "Medical billing": "medical billing|claims", "Coding (ICD-10, CPT)": "icd-?10|(?-i:CPT) cod\\w*", "Insurance verification": "insurance verif\\w*|prior auth\\w*|eligibility",
    "Scheduling": "scheduling", "Front desk": "front desk|check-?in", "Telehealth": "telehealth|telemedicine", "Therapy notes": "progress notes|treatment plans?", "CBT": "(?-i:CBT)|cognitive behavioral", "ABA": "(?-i:ABA)|applied behavior analysis",
    "X-ray": "x-?rays?|radiograph\\w*", "MRI": "(?-i:MRI)", "CT": "(?-i:CT) (?:scan\\w*|tech\\w*)", "Ultrasound": "ultrasound|sonograph\\w*", "Dental assisting": "dental assist\\w*|chairside", "Spanish": "spanish|bilingual", "Customer service": "customer service",
}
HEALTH_TITLE = (
    r"surg(?!e\b)|scrub|first assist|operating room|sterile proc|nurs(?!ery)|\bRN\b|\bLPN\b|\bCNA\b|medical assist|patient|phlebotom|therapist|"
    r"radiolog|sonograph|hygienist|dental|caregiver|clinic(?:al)? (?!data|research|trial)|medical (?:bill|cod|recept|office)|behavior tech"
)
EVERYDAY = {
    "Cash handling": "cash handling|handl(?:e|es|ing) cash|cash registers?", "Point of sale": "(?-i:POS)(?: systems?)?|point[- ]of[- ]sale", "Merchandising": "merchandising",
    "Customer service": "customer service|guest service", "Inventory": "inventory", "Food safety": "food safety|food handl\\w*|servsafe", "Cooking": "cooking|food prep\\w*",
    "Forklift": "forklifts?", "CDL": "(?-i:CDL)", "Driver's license": "driver.?s licen[cs]e", "Shipping and receiving": "shipping (?:and|&) receiving", "RF scanner": "rf scann\\w*|barcode",
    "OSHA": "(?-i:OSHA)", "HVAC": "hvac", "EPA 608": "epa (?:section )?608|epa cert\\w*|universal epa", "Electrical": "electrical", "Plumbing": "plumbing", "Carpentry": "carpentry|drywall",
    "Welding": "weld(?:ing|er)", "Blueprint reading": "blueprints?|schematics", "Hand and power tools": "power tools|hand tools", "Preventive maintenance": "prevent(?:at)?ive maintenance",
    "PLCs": "(?-i:PLC)s?", "Lifting": "lift(?:ing)? (?:up to )?\\d+", "Microsoft Office": "microsoft office|ms office|microsoft word", "Excel": "(?-i:Excel)", "Data entry": "data entry",
    "Calendar management": "calendar management|manag(?:e|es|ing) calendars?", "Phones": "multi-?line phones?|answer(?:ing)? phones|phone calls", "Scheduling": "scheduling", "Typing": "typing|(?-i:WPM)",
    "Child care": "child ?care", "Lesson planning": "lesson plan\\w*", "Teaching certificate": "teach(?:er|ing) (?:certificat\\w*|licen\\w*)", "CPR": "(?-i:CPR)|first aid",
    "Guard card": "guard (?:card|licen[cs]e)|security licen[cs]e", "Patrol": "patrols?", "Cleaning": "clean(?:ing|liness)|sanitiz\\w*", "Spanish": "spanish|bilingual",
}
BUSINESS = {
    "Product roadmaps": "roadmaps?", "Agile": "agile", "Scrum": "scrum", "PMP": "(?-i:PMP)", "Smartsheet": "smartsheet", "Microsoft Project": "(?:ms|microsoft) project", "Stakeholder management": "stakeholders?",
    "User research": "user (?:research|interviews?)", "Risk management": "risk management|risk registers?", "Process improvement": "process improvements?|continuous improvement", "Lean": "(?-i:Lean)(?! into)", "Six Sigma": "six sigma",
    "ERP": "(?-i:ERP)", "SAP": "(?-i:SAP)", "NetSuite": "netsuite", "Procurement": "procurement|purchasing", "Strategic sourcing": "sourcing", "Inventory management": "inventory", "Logistics": "logistics", "Contract negotiation": "negotiat(?:e|ion|ing|ions)",
    "Supply planning": "(?:supply|demand|production|material) planning|(?-i:MRP|S&OP)", "Leasing": "leas(?:es|ing)", "Fair housing": "fair housing", "Yardi": "yardi", "Property management": "property management", "Underwriting": "underwriting",
}
LEGAL = {
    "Bar admission": "bar admission|admitted to (?:the|practice)|licensed to practice law|state bar", "Contract drafting": "draft(?:ing)?[^.]{0,30}(?:contracts?|agreements?)|contracts? (?:drafting|review)", "Litigation": "litigation", "Legal research": "legal research|westlaw|lexis\\w*",
    "Commercial contracts": "commercial (?:contracts?|agreements?|transactions?)", "Intellectual property": "intellectual property|(?-i:IP) (?:law|matters|rights)|patents?|trademarks?", "Employment law": "employment law", "Corporate governance": "corporate governance",
    "Privacy law": "(?-i:GDPR|CCPA)|privacy laws?", "Regulatory compliance": "regulatory (?:compliance|requirements|affairs)", "AML/KYC": "(?-i:AML|KYC)|anti-money", "Risk assessment": "risk assessments?", "Policy writing": "polic(?:y|ies) (?:writing|development|drafting)|(?:write|draft|develop)[^.]{0,20}polic(?:y|ies)",
    "Investigations": "investigations?", "Audits": "audits?|auditing", "AI governance": "ai (?:governance|policy|safety|risk)|responsible ai", "Trust and safety": "trust (?:and|&) safety|content moderation", "eDiscovery": "e-?discovery", "Case management": "case management", "Export controls": "export controls?|(?-i:ITAR|EAR99)",
}
ENGINEERING = {
    "SolidWorks": "solidworks", "AutoCAD": "autocad", "CATIA": "catia", "Siemens NX": "(?:siemens|unigraphics) nx|(?-i:NX)", "Creo": "(?-i:Creo)", "MATLAB": "matlab", "Simulink": "simulink", "ANSYS": "ansys", "Finite element analysis": "finite element|(?-i:FEA)", "GD&T": "gd&t|geometric dimensioning",
    "PLCs": "(?-i:PLCs?)|programmable logic", "LabVIEW": "labview", "Altium": "altium", "PCB design": "(?-i:PCBA?s?)|circuit board", "Python": "python", "C++": "c\\+\\+", "CNC machining": "(?-i:CNC)|machining", "Welding": "weld(?:ing|s)?", "Soldering": "solder(?:ing)?", "Root cause analysis": "root cause",
    "Lean manufacturing": "lean manufacturing|(?-i:Lean)(?! into)|six sigma", "Design for manufacturing": "design for manufactur\\w*|(?-i:DFM)", "FMEA": "(?-i:FMEA)", "PE license": "professional engineer|(?-i:PE) licen[cs]e", "EIT": "(?-i:EIT|FE exam)", "Systems engineering": "systems engineering", "Requirements management": "requirements (?:management|definition)|(?-i:DOORS)",
    "Test procedures": "test (?:procedures?|plans?|equipment)", "Quality control": "quality (?:control|assurance|systems?)|iso ?9001|as ?9100", "Blueprint reading": "blueprints?|engineering drawings?|schematics?", "Thermal analysis": "thermal (?:analysis|management|modeling)", "RF": "(?-i:RF)", "Power systems": "power (?:systems?|distribution|electronics)", "Revit": "revit", "Civil 3D": "civil 3d",
}
GROUPS = {
    "business": {**SHARED, **BUSINESS}, "legal": {**SHARED, **LEGAL}, "engineering": ENGINEERING,
    "health": {**HEALTH_LICENSES, **HEALTH},
    "sales": {**SHARED, **SALES}, "marketing": {**SHARED, **MARKETING},
    "finance": {**SHARED, **FINANCE}, "hr": {**SHARED, **HR},
    "everyday": EVERYDAY,
}
