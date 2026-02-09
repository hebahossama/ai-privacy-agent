# test_cases.py : DISCLAMER THESE ARE AI Generated test cases for this evaluation task
# Ground truth test cases for PII detection evaluation
# 100 samples covering various PII types and edge cases

GROUND_TRUTH_SAMPLES = [
    # Samples 1-5: Basic mixed PII
    {
        "text": """John Smith was born on 03/15/1985. Contact: john.smith@email.com or (555) 123-4567.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "John"},
            {"type": "LAST_NAME", "value": "Smith"},
            {"type": "BIRTHDATE", "value": "03/15/1985"},
            {"type": "EMAIL", "value": "john.smith@email.com"},
            {"type": "PHONE", "value": "(555) 123-4567"}
        ]
    },
    {
        "text": """Dear Sarah, Your account was created on January 5, 2024. Date of birth: 1990-07-22.""",
        "expected": [
            {"type": "NAME", "value": "Sarah"},
            {"type": "DATE", "value": "January 5, 2024"},
            {"type": "BIRTHDATE", "value": "1990-07-22"}
        ]
    },
    {
        "text": """Dr. Maria Garcia (DOB: 12-25-1978) can be reached at maria.garcia@hospital.org.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Maria"},
            {"type": "LAST_NAME", "value": "Garcia"},
            {"type": "BIRTHDATE", "value": "12-25-1978"},
            {"type": "EMAIL", "value": "maria.garcia@hospital.org"}
        ]
    },
    {
        "text": """Patient: Ahmed Mohamed, Born: 15/08/1992, Phone: +1-555-987-6543""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Ahmed"},
            {"type": "LAST_NAME", "value": "Mohamed"},
            {"type": "BIRTHDATE", "value": "15/08/1992"},
            {"type": "PHONE", "value": "+1-555-987-6543"}
        ]
    },
    {
        "text": """Calvin Klein, birthdate 19/11/1942, contact: info@calvinklein.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Calvin"},
            {"type": "LAST_NAME", "value": "Klein"},
            {"type": "BIRTHDATE", "value": "19/11/1942"},
            {"type": "EMAIL", "value": "info@calvinklein.com"}
        ]
    },
    
    # Samples 6-10: BIRTHDATE vs DATE edge cases
    {
        "text": """Employee Robert Chen, birth date: 1988-04-22, started on 2020-01-15.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Robert"},
            {"type": "LAST_NAME", "value": "Chen"},
            {"type": "BIRTHDATE", "value": "1988-04-22"},
            {"type": "DATE", "value": "2020-01-15"}
        ]
    },
    {
        "text": """Meeting scheduled for 03/20/2024. Please confirm by 03/15/2024.""",
        "expected": [
            {"type": "DATE", "value": "03/20/2024"},
            {"type": "DATE", "value": "03/15/2024"}
        ]
    },
    {
        "text": """Lisa Anderson (Birthday: July 4, 1995) will attend the July 4, 2024 celebration.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Lisa"},
            {"type": "LAST_NAME", "value": "Anderson"},
            {"type": "BIRTHDATE", "value": "July 4, 1995"},
            {"type": "DATE", "value": "July 4, 2024"}
        ]
    },
    {
        "text": """Dr. James Wilson, DOB 06-18-1972, appointment on 06-18-2024.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "James"},
            {"type": "LAST_NAME", "value": "Wilson"},
            {"type": "BIRTHDATE", "value": "06-18-1972"},
            {"type": "DATE", "value": "06-18-2024"}
        ]
    },
    {
        "text": """Patient record: Emma Thompson was born on 11/22/1980.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Emma"},
            {"type": "LAST_NAME", "value": "Thompson"},
            {"type": "BIRTHDATE", "value": "11/22/1980"}
        ]
    },
    
    # Samples 11-20: NAME vs FIRST_NAME/LAST_NAME
    {
        "text": """Dear Michael, your appointment is confirmed.""",
        "expected": [
            {"type": "NAME", "value": "Michael"}
        ]
    },
    {
        "text": """Hello Jennifer, thank you for your inquiry.""",
        "expected": [
            {"type": "NAME", "value": "Jennifer"}
        ]
    },
    {
        "text": """Contract between David Miller and the company.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "David"},
            {"type": "LAST_NAME", "value": "Miller"}
        ]
    },
    {
        "text": """Regards, Thomas""",
        "expected": [
            {"type": "NAME", "value": "Thomas"}
        ]
    },
    {
        "text": """Attention: Rachel Green and Monica Geller""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Rachel"},
            {"type": "LAST_NAME", "value": "Green"},
            {"type": "FIRST_NAME", "value": "Monica"},
            {"type": "LAST_NAME", "value": "Geller"}
        ]
    },
    {
        "text": """Best, Christopher""",
        "expected": [
            {"type": "NAME", "value": "Christopher"}
        ]
    },
    {
        "text": """Please contact Elizabeth Brown for more information.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Elizabeth"},
            {"type": "LAST_NAME", "value": "Brown"}
        ]
    },
    {
        "text": """To: Daniel, From: Office Manager""",
        "expected": [
            {"type": "NAME", "value": "Daniel"}
        ]
    },
    {
        "text": """Application from Matthew Rodriguez, reviewed by Jessica Lee.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Matthew"},
            {"type": "LAST_NAME", "value": "Rodriguez"},
            {"type": "FIRST_NAME", "value": "Jessica"},
            {"type": "LAST_NAME", "value": "Lee"}
        ]
    },
    {
        "text": """Hi Sophie, looking forward to our meeting.""",
        "expected": [
            {"type": "NAME", "value": "Sophie"}
        ]
    },
    
    # Samples 21-25: EMAIL variations
    {
        "text": """Contact us at support@company.com or sales@company.net""",
        "expected": [
            {"type": "EMAIL", "value": "support@company.com"},
            {"type": "EMAIL", "value": "sales@company.net"}
        ]
    },
    {
        "text": """My email is alex.johnson123@gmail.com""",
        "expected": [
            {"type": "EMAIL", "value": "alex.johnson123@gmail.com"}
        ]
    },
    {
        "text": """Forward to: team.lead@organization.org and admin@site.co.uk""",
        "expected": [
            {"type": "EMAIL", "value": "team.lead@organization.org"},
            {"type": "EMAIL", "value": "admin@site.co.uk"}
        ]
    },
    {
        "text": """Email: user_name@domain-name.com""",
        "expected": [
            {"type": "EMAIL", "value": "user_name@domain-name.com"}
        ]
    },
    {
        "text": """Reply to info@hospital.org for medical records.""",
        "expected": [
            {"type": "EMAIL", "value": "info@hospital.org"}
        ]
    },
    
    # Samples 26-30: PHONE variations
    {
        "text": """Call me at 555-1234 or (555) 567-8900""",
        "expected": [
            {"type": "PHONE", "value": "555-1234"},
            {"type": "PHONE", "value": "(555) 567-8900"}
        ]
    },
    {
        "text": """Mobile: +1 (555) 123-4567, Office: +1-555-765-4321""",
        "expected": [
            {"type": "PHONE", "value": "+1 (555) 123-4567"},
            {"type": "PHONE", "value": "+1-555-765-4321"}
        ]
    },
    {
        "text": """Phone number: 1-800-FLOWERS (1-800-356-9377)""",
        "expected": [
            {"type": "PHONE", "value": "1-800-356-9377"}
        ]
    },
    {
        "text": """Contact: 555.123.4567 ext. 890""",
        "expected": [
            {"type": "PHONE", "value": "555.123.4567"}
        ]
    },
    {
        "text": """Emergency: 911, Non-emergency: (555) 000-0001""",
        "expected": [
            {"type": "PHONE", "value": "(555) 000-0001"}
        ]
    },
    
    # Samples 31-35: Complex mixed scenarios
    {
        "text": """Client: Patricia Williams, DOB: 1975-09-30, Email: p.williams@email.com, Phone: 555-9876""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Patricia"},
            {"type": "LAST_NAME", "value": "Williams"},
            {"type": "BIRTHDATE", "value": "1975-09-30"},
            {"type": "EMAIL", "value": "p.williams@email.com"},
            {"type": "PHONE", "value": "555-9876"}
        ]
    },
    {
        "text": """Meeting with Kevin Davis on 03/15/2024, born 1985-03-15, kevin.d@company.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Kevin"},
            {"type": "LAST_NAME", "value": "Davis"},
            {"type": "DATE", "value": "03/15/2024"},
            {"type": "BIRTHDATE", "value": "1985-03-15"},
            {"type": "EMAIL", "value": "kevin.d@company.com"}
        ]
    },
    {
        "text": """Applicant: Samantha Lee, Birthday: Dec 10, 1990, samantha.lee@gmail.com, (555) 111-2222""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Samantha"},
            {"type": "LAST_NAME", "value": "Lee"},
            {"type": "BIRTHDATE", "value": "Dec 10, 1990"},
            {"type": "EMAIL", "value": "samantha.lee@gmail.com"},
            {"type": "PHONE", "value": "(555) 111-2222"}
        ]
    },
    {
        "text": """Dear Oliver, Your birth date 05/20/1988 is on file. Contact: 555-3333""",
        "expected": [
            {"type": "NAME", "value": "Oliver"},
            {"type": "BIRTHDATE", "value": "05/20/1988"},
            {"type": "PHONE", "value": "555-3333"}
        ]
    },
    {
        "text": """Student: Isabella Martinez, born on 2005-08-15, parents: carlos.m@email.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Isabella"},
            {"type": "LAST_NAME", "value": "Martinez"},
            {"type": "BIRTHDATE", "value": "2005-08-15"},
            {"type": "EMAIL", "value": "carlos.m@email.com"}
        ]
    },
    
    # Samples 36-40: Date variations (non-birth)
    {
        "text": """Invoice date: 01/15/2024, Due date: 02/15/2024""",
        "expected": [
            {"type": "DATE", "value": "01/15/2024"},
            {"type": "DATE", "value": "02/15/2024"}
        ]
    },
    {
        "text": """Appointment scheduled for March 20, 2024 at 2:00 PM.""",
        "expected": [
            {"type": "DATE", "value": "March 20, 2024"}
        ]
    },
    {
        "text": """Contract signed on 2023-12-01, effective 2024-01-01.""",
        "expected": [
            {"type": "DATE", "value": "2023-12-01"},
            {"type": "DATE", "value": "2024-01-01"}
        ]
    },
    {
        "text": """Event: Conference on 04/15/2024, Registration deadline: 04/01/2024""",
        "expected": [
            {"type": "DATE", "value": "04/15/2024"},
            {"type": "DATE", "value": "04/01/2024"}
        ]
    },
    {
        "text": """Delivery expected by May 5, 2024""",
        "expected": [
            {"type": "DATE", "value": "May 5, 2024"}
        ]
    },
    
    # Samples 41-45: International names
    {
        "text": """Patient: Yuki Tanaka, DOB: 1990-03-25, yuki.tanaka@email.jp""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Yuki"},
            {"type": "LAST_NAME", "value": "Tanaka"},
            {"type": "BIRTHDATE", "value": "1990-03-25"},
            {"type": "EMAIL", "value": "yuki.tanaka@email.jp"}
        ]
    },
    {
        "text": """Employee: Pierre Dubois, born 1985-07-14, pierre.d@company.fr""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Pierre"},
            {"type": "LAST_NAME", "value": "Dubois"},
            {"type": "BIRTHDATE", "value": "1985-07-14"},
            {"type": "EMAIL", "value": "pierre.d@company.fr"}
        ]
    },
    {
        "text": """Client: Hans Mueller, Birthday: 15.04.1978, hans.mueller@email.de""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Hans"},
            {"type": "LAST_NAME", "value": "Mueller"},
            {"type": "BIRTHDATE", "value": "15.04.1978"},
            {"type": "EMAIL", "value": "hans.mueller@email.de"}
        ]
    },
    {
        "text": """Student: Sofia Rossi, birth date: 2000-09-10, sofia.r@university.it""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Sofia"},
            {"type": "LAST_NAME", "value": "Rossi"},
            {"type": "BIRTHDATE", "value": "2000-09-10"},
            {"type": "EMAIL", "value": "sofia.r@university.it"}
        ]
    },
    {
        "text": """Applicant: Wang Wei, DOB: 1992-11-20, wangwei@email.cn""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Wang"},
            {"type": "LAST_NAME", "value": "Wei"},
            {"type": "BIRTHDATE", "value": "1992-11-20"},
            {"type": "EMAIL", "value": "wangwei@email.cn"}
        ]
    },
    
    # Samples 46-50: Edge cases
    {
        "text": """The meeting on 01/01/2024 was rescheduled to 01/08/2024.""",
        "expected": [
            {"type": "DATE", "value": "01/01/2024"},
            {"type": "DATE", "value": "01/08/2024"}
        ]
    },
    {
        "text": """William O'Brien Jr., born on 1980-12-25, wobrien@email.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "William"},
            {"type": "LAST_NAME", "value": "O'Brien"},
            {"type": "BIRTHDATE", "value": "1980-12-25"},
            {"type": "EMAIL", "value": "wobrien@email.com"}
        ]
    },
    {
        "text": """Dr. Sarah-Jane Smith, birth date: 1975-06-30, dr.smith@clinic.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Sarah-Jane"},
            {"type": "LAST_NAME", "value": "Smith"},
            {"type": "BIRTHDATE", "value": "1975-06-30"},
            {"type": "EMAIL", "value": "dr.smith@clinic.com"}
        ]
    },
    {
        "text": """Contact Mary Ann Johnson at maryann.j@company.com or 555-7890""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Mary"},
            {"type": "LAST_NAME", "value": "Johnson"},
            {"type": "EMAIL", "value": "maryann.j@company.com"},
            {"type": "PHONE", "value": "555-7890"}
        ]
    },
    {
        "text": """De La Cruz, Jose, DOB: 03-15-1995, jose.delacruz@email.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Jose"},
            {"type": "LAST_NAME", "value": "De La Cruz"},
            {"type": "BIRTHDATE", "value": "03-15-1995"},
            {"type": "EMAIL", "value": "jose.delacruz@email.com"}
        ]
    },
    
    # Samples 51-55: No PII edge cases
    {
        "text": """The conference will be held in March at the convention center.""",
        "expected": []
    },
    {
        "text": """Please review the document and provide feedback by Friday.""",
        "expected": []
    },
    {
        "text": """Total amount: $1,500.00. Payment method: Credit card ending in 4567.""",
        "expected": []
    },
    {
        "text": """Product code: ABC-123, Quantity: 50 units, Price: $25.99 each""",
        "expected": []
    },
    {
        "text": """The project deadline is next quarter. Budget approved for expansion.""",
        "expected": []
    },
    
    # Samples 56-60: Ambiguous cases
    {
        "text": """Dear Dr. Thompson, regarding patient care protocols.""",
        "expected": [
            {"type": "NAME", "value": "Thompson"}
        ]
    },
    {
        "text": """Professor Anderson will teach the course starting in September.""",
        "expected": [
            {"type": "NAME", "value": "Anderson"}
        ]
    },
    {
        "text": """Manager Jessica Taylor approved the request on 02/20/2024.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Jessica"},
            {"type": "LAST_NAME", "value": "Taylor"},
            {"type": "DATE", "value": "02/20/2024"}
        ]
    },
    {
        "text": """Attorney Robert Kim represents the defendant.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Robert"},
            {"type": "LAST_NAME", "value": "Kim"}
        ]
    },
    {
        "text": """Coach Martinez scheduled practice for 03/10/2024.""",
        "expected": [
            {"type": "NAME", "value": "Martinez"},
            {"type": "DATE", "value": "03/10/2024"}
        ]
    },
    
    # Samples 61-65: Multiple people
    {
        "text": """Team members: Alice Wong, Bob Peterson, and Carol Singh.""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Alice"},
            {"type": "LAST_NAME", "value": "Wong"},
            {"type": "FIRST_NAME", "value": "Bob"},
            {"type": "LAST_NAME", "value": "Peterson"},
            {"type": "FIRST_NAME", "value": "Carol"},
            {"type": "LAST_NAME", "value": "Singh"}
        ]
    },
    {
        "text": """CC: mike.jones@co.com, lisa.white@co.com, tom.brown@co.com""",
        "expected": [
            {"type": "EMAIL", "value": "mike.jones@co.com"},
            {"type": "EMAIL", "value": "lisa.white@co.com"},
            {"type": "EMAIL", "value": "tom.brown@co.com"}
        ]
    },
    {
        "text": """Attendees: Nathan, Emily, and Marcus.""",
        "expected": [
            {"type": "NAME", "value": "Nathan"},
            {"type": "NAME", "value": "Emily"},
            {"type": "NAME", "value": "Marcus"}
        ]
    },
    {
        "text": """Contact numbers: (555) 111-1111, (555) 222-2222, (555) 333-3333""",
        "expected": [
            {"type": "PHONE", "value": "(555) 111-1111"},
            {"type": "PHONE", "value": "(555) 222-2222"},
            {"type": "PHONE", "value": "(555) 333-3333"}
        ]
    },
    {
        "text": """References: Dr. Adams, Prof. Baker, Ms. Clark""",
        "expected": [
            {"type": "NAME", "value": "Adams"},
            {"type": "NAME", "value": "Baker"},
            {"type": "NAME", "value": "Clark"}
        ]
    },
    
    # Samples 66-70: Real-world scenarios
    {
        "text": """Patient discharge summary: Gregory House MD, patient since 2020-05-15, DOB: 1959-06-11""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Gregory"},
            {"type": "LAST_NAME", "value": "House"},
            {"type": "DATE", "value": "2020-05-15"},
            {"type": "BIRTHDATE", "value": "1959-06-11"}
        ]
    },
    {
        "text": """Insurance claim: Member Anna Rodriguez, birth date 1988-04-22, Policy effective 2023-01-01""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Anna"},
            {"type": "LAST_NAME", "value": "Rodriguez"},
            {"type": "BIRTHDATE", "value": "1988-04-22"},
            {"type": "DATE", "value": "2023-01-01"}
        ]
    },
    {
        "text": """HR Record: Employee #12345, Name: Frank Miller, Hire date: 2019-03-15, Born: 1985-11-20""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Frank"},
            {"type": "LAST_NAME", "value": "Miller"},
            {"type": "DATE", "value": "2019-03-15"},
            {"type": "BIRTHDATE", "value": "1985-11-20"}
        ]
    },
    {
        "text": """Legal notice: Defendant Grace Turner, DOB 1975-08-30, court date 2024-06-15""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Grace"},
            {"type": "LAST_NAME", "value": "Turner"},
            {"type": "BIRTHDATE", "value": "1975-08-30"},
            {"type": "DATE", "value": "2024-06-15"}
        ]
    },
    {
        "text": """School enrollment: Student Henry Wilson, Birthday: 2010-09-05, Parent: h.wilson.sr@email.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Henry"},
            {"type": "LAST_NAME", "value": "Wilson"},
            {"type": "BIRTHDATE", "value": "2010-09-05"},
            {"type": "EMAIL", "value": "h.wilson.sr@email.com"}
        ]
    },
    
    # Samples 71-75: Tricky formatting
    {
        "text": """Name:Thompson,George|DOB:1970-01-15|Email:g.thompson@email.com|Phone:555-4444""",
        "expected": [
            {"type": "FIRST_NAME", "value": "George"},
            {"type": "LAST_NAME", "value": "Thompson"},
            {"type": "BIRTHDATE", "value": "1970-01-15"},
            {"type": "EMAIL", "value": "g.thompson@email.com"},
            {"type": "PHONE", "value": "555-4444"}
        ]
    },
    {
        "text": """PATIENT: HARRIS, NICOLE / DOB: 12.15.1992 / PHONE: (555)888-9999""",
        "expected": [
            {"type": "FIRST_NAME", "value": "NICOLE"},
            {"type": "LAST_NAME", "value": "HARRIS"},
            {"type": "BIRTHDATE", "value": "12.15.1992"},
            {"type": "PHONE", "value": "(555)888-9999"}
        ]
    },
    {
        "text": """Subscriber info - Name: Ian Foster | Born: 05/25/1983 | Email: ian.foster@provider.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Ian"},
            {"type": "LAST_NAME", "value": "Foster"},
            {"type": "BIRTHDATE", "value": "05/25/1983"},
            {"type": "EMAIL", "value": "ian.foster@provider.com"}
        ]
    },
    {
        "text": """APPLICANT DATA: JULIA MARTIN, BIRTHDATE: 1995/07/30, CONTACT: 555.666.7777""",
        "expected": [
            {"type": "FIRST_NAME", "value": "JULIA"},
            {"type": "LAST_NAME", "value": "MARTIN"},
            {"type": "BIRTHDATE", "value": "1995/07/30"},
            {"type": "PHONE", "value": "555.666.7777"}
        ]
    },
    {
        "text": """[CONFIDENTIAL] Subject: Karen Lewis - Birth: 1980-10-10 - Mobile: +1-555-123-0000""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Karen"},
            {"type": "LAST_NAME", "value": "Lewis"},
            {"type": "BIRTHDATE", "value": "1980-10-10"},
            {"type": "PHONE", "value": "+1-555-123-0000"}
        ]
    },
    
    # Samples 76-80: Final edge cases
    {
        "text": """Membership: Lauren Phillips, signup 2023-11-11, birthday 1990-11-11, lauren.p@site.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Lauren"},
            {"type": "LAST_NAME", "value": "Phillips"},
            {"type": "DATE", "value": "2023-11-11"},
            {"type": "BIRTHDATE", "value": "1990-11-11"},
            {"type": "EMAIL", "value": "lauren.p@site.com"}
        ]
    },
    {
        "text": """Certificate issued to: Marcus Bell on 2024-02-20, valid until 2025-02-20""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Marcus"},
            {"type": "LAST_NAME", "value": "Bell"},
            {"type": "DATE", "value": "2024-02-20"},
            {"type": "DATE", "value": "2025-02-20"}
        ]
    },
    {
        "text": """Reservation for Nina Davis, check-in 04/01/2024, checkout 04/05/2024, nina.d@travel.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Nina"},
            {"type": "LAST_NAME", "value": "Davis"},
            {"type": "DATE", "value": "04/01/2024"},
            {"type": "DATE", "value": "04/05/2024"},
            {"type": "EMAIL", "value": "nina.d@travel.com"}
        ]
    },
    {
        "text": """Order confirmation: Oscar Green, ordered 2024-03-10, delivery 2024-03-15, oscar.green@shop.com""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Oscar"},
            {"type": "LAST_NAME", "value": "Green"},
            {"type": "DATE", "value": "2024-03-10"},
            {"type": "DATE", "value": "2024-03-15"},
            {"type": "EMAIL", "value": "oscar.green@shop.com"}
        ]
    },
    {
        "text": """Best regards, Paula""",
        "expected": [
            {"type": "NAME", "value": "Paula"}
        ]
    },
    
    # Samples 81-85: Additional phone formats
    {
        "text": """Office: 555-0001, Mobile: 555-0002, Fax: 555-0003""",
        "expected": [
            {"type": "PHONE", "value": "555-0001"},
            {"type": "PHONE", "value": "555-0002"},
            {"type": "PHONE", "value": "555-0003"}
        ]
    },
    {
        "text": """International: +44-20-1234-5678, Local: (555) 999-8888""",
        "expected": [
            {"type": "PHONE", "value": "+44-20-1234-5678"},
            {"type": "PHONE", "value": "(555) 999-8888"}
        ]
    },
    {
        "text": """Primary contact: 555.111.2222, Secondary: 555.333.4444""",
        "expected": [
            {"type": "PHONE", "value": "555.111.2222"},
            {"type": "PHONE", "value": "555.333.4444"}
        ]
    },
    {
        "text": """Customer service: 1-888-555-0000 (toll-free)""",
        "expected": [
            {"type": "PHONE", "value": "1-888-555-0000"}
        ]
    },
    {
        "text": """Direct line: +1.555.777.8888, Reception: +1.555.777.9999""",
        "expected": [
            {"type": "PHONE", "value": "+1.555.777.8888"},
            {"type": "PHONE", "value": "+1.555.777.9999"}
        ]
    },
    
    # Samples 86-90: Additional email formats
    {
        "text": """Primary: admin@company.org, Backup: backup@company.org""",
        "expected": [
            {"type": "EMAIL", "value": "admin@company.org"},
            {"type": "EMAIL", "value": "backup@company.org"}
        ]
    },
    {
        "text": """Personal: john.doe123@gmail.com, Work: j.doe@corporation.com""",
        "expected": [
            {"type": "EMAIL", "value": "john.doe123@gmail.com"},
            {"type": "EMAIL", "value": "j.doe@corporation.com"}
        ]
    },
    {
        "text": """Support tickets: support_team@helpdesk.co""",
        "expected": [
            {"type": "EMAIL", "value": "support_team@helpdesk.co"}
        ]
    },
    {
        "text": """Automated responses from no-reply@service.net""",
        "expected": [
            {"type": "EMAIL", "value": "no-reply@service.net"}
        ]
    },
    {
        "text": """Contact: first.last@sub.domain.com or info@domain.com""",
        "expected": [
            {"type": "EMAIL", "value": "first.last@sub.domain.com"},
            {"type": "EMAIL", "value": "info@domain.com"}
        ]
    },
    
    # Samples 91-95: Mixed complex scenarios
    {
        "text": """Vendor: Zhang Li, DOB: 1982-03-18, Email: zhang.li@vendor.cn, Phone: +86-555-1234""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Zhang"},
            {"type": "LAST_NAME", "value": "Li"},
            {"type": "BIRTHDATE", "value": "1982-03-18"},
            {"type": "EMAIL", "value": "zhang.li@vendor.cn"},
            {"type": "PHONE", "value": "+86-555-1234"}
        ]
    },
    {
        "text": """Consultant: Dr. Raj Patel, born 1978-11-05, raj.patel@consulting.com, Office: (555) 246-8135""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Raj"},
            {"type": "LAST_NAME", "value": "Patel"},
            {"type": "BIRTHDATE", "value": "1978-11-05"},
            {"type": "EMAIL", "value": "raj.patel@consulting.com"},
            {"type": "PHONE", "value": "(555) 246-8135"}
        ]
    },
    {
        "text": """Contractor: Maria Santos, Birthday: 09/12/1991, maria.s@contractors.net, Tel: 555-8642""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Maria"},
            {"type": "LAST_NAME", "value": "Santos"},
            {"type": "BIRTHDATE", "value": "09/12/1991"},
            {"type": "EMAIL", "value": "maria.s@contractors.net"},
            {"type": "PHONE", "value": "555-8642"}
        ]
    },
    {
        "text": """Investor: Ahmed Al-Rashid, DOB: 1965-04-30, a.alrashid@investments.ae, +971-555-0123""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Ahmed"},
            {"type": "LAST_NAME", "value": "Al-Rashid"},
            {"type": "BIRTHDATE", "value": "1965-04-30"},
            {"type": "EMAIL", "value": "a.alrashid@investments.ae"},
            {"type": "PHONE", "value": "+971-555-0123"}
        ]
    },
    {
        "text": """Partner: Elena Kowalski, birth date: 1987-07-25, elena.k@partners.pl, Mobile: +48-555-9876""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Elena"},
            {"type": "LAST_NAME", "value": "Kowalski"},
            {"type": "BIRTHDATE", "value": "1987-07-25"},
            {"type": "EMAIL", "value": "elena.k@partners.pl"},
            {"type": "PHONE", "value": "+48-555-9876"}
        ]
    },
    
    # Samples 96-100: Final stress tests
    {
        "text": """Application received 01/10/2024 from Carlos Mendez (DOB: 1993-02-14), email: c.mendez@app.com, phone: (555) 147-2580, scheduled interview: 01/25/2024""",
        "expected": [
            {"type": "DATE", "value": "01/10/2024"},
            {"type": "FIRST_NAME", "value": "Carlos"},
            {"type": "LAST_NAME", "value": "Mendez"},
            {"type": "BIRTHDATE", "value": "1993-02-14"},
            {"type": "EMAIL", "value": "c.mendez@app.com"},
            {"type": "PHONE", "value": "(555) 147-2580"},
            {"type": "DATE", "value": "01/25/2024"}
        ]
    },
    {
        "text": """Patient visit: Fatima Hassan, born 1986-08-20, seen on 02/15/2024, next appointment 03/15/2024, contact: f.hassan@health.org or 555-3691""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Fatima"},
            {"type": "LAST_NAME", "value": "Hassan"},
            {"type": "BIRTHDATE", "value": "1986-08-20"},
            {"type": "DATE", "value": "02/15/2024"},
            {"type": "DATE", "value": "03/15/2024"},
            {"type": "EMAIL", "value": "f.hassan@health.org"},
            {"type": "PHONE", "value": "555-3691"}
        ]
    },
    {
        "text": """Membership: Tyler Brooks and Jordan Casey, joined 2023-06-01, renewal 2024-06-01, tyler.b@members.org, jordan.c@members.org""",
        "expected": [
            {"type": "FIRST_NAME", "value": "Tyler"},
            {"type": "LAST_NAME", "value": "Brooks"},
            {"type": "FIRST_NAME", "value": "Jordan"},
            {"type": "LAST_NAME", "value": "Casey"},
            {"type": "DATE", "value": "2023-06-01"},
            {"type": "DATE", "value": "2024-06-01"},
            {"type": "EMAIL", "value": "tyler.b@members.org"},
            {"type": "EMAIL", "value": "jordan.c@members.org"}
        ]
    },
    {
        "text": """Dear Valued Customer, your policy renewal is due on 05/30/2024. Please contact us at support@insurance.com or call (555) 789-0123.""",
        "expected": [
            {"type": "DATE", "value": "05/30/2024"},
            {"type": "EMAIL", "value": "support@insurance.com"},
            {"type": "PHONE", "value": "(555) 789-0123"}
        ]
    },
    {
        "text": """The company retreat on 07/15/2024 has been confirmed. All staff must RSVP by 07/01/2024 to events@company.com.""",
        "expected": [
            {"type": "DATE", "value": "07/15/2024"},
            {"type": "DATE", "value": "07/01/2024"},
            {"type": "EMAIL", "value": "events@company.com"}
        ]
    }
]