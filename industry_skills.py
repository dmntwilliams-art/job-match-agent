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
GROUPS = {
    "sales": {**SHARED, **SALES}, "marketing": {**SHARED, **MARKETING},
    "finance": {**SHARED, **FINANCE}, "hr": {**SHARED, **HR},
}
