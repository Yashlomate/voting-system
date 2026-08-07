from django.core.management.base import BaseCommand
from datetime import date
from voting.models import State, District, Taluka, Village, Voter, Party, Candidate


class Command(BaseCommand):
    help = 'Seed demo data for Online Voting System'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        mh, _ = State.objects.get_or_create(name='Maharashtra', defaults={'code': 'MH'})
        dl, _ = State.objects.get_or_create(name='Delhi', defaults={'code': 'DL'})
        ka, _ = State.objects.get_or_create(name='Karnataka', defaults={'code': 'KA'})

        mumbai, _ = District.objects.get_or_create(name='Mumbai', defaults={'state': mh})
        pune, _ = District.objects.get_or_create(name='Pune', defaults={'state': mh})
        north_delhi, _ = District.objects.get_or_create(name='North Delhi', defaults={'state': dl})
        bengaluru, _ = District.objects.get_or_create(name='Bengaluru Urban', defaults={'state': ka})

        andheri_t, _ = Taluka.objects.get_or_create(name='Andheri', defaults={'district': mumbai})
        dadar_t, _ = Taluka.objects.get_or_create(name='Dadar', defaults={'district': mumbai})
        haveli, _ = Taluka.objects.get_or_create(name='Haveli', defaults={'district': pune})
        rohini_t, _ = Taluka.objects.get_or_create(name='Rohini', defaults={'district': north_delhi})
        yelahanka, _ = Taluka.objects.get_or_create(name='Yelahanka', defaults={'district': bengaluru})

        v1, _ = Village.objects.get_or_create(name='Andheri East', defaults={'taluka': andheri_t})
        v2, _ = Village.objects.get_or_create(name='Versova', defaults={'taluka': andheri_t})
        v3, _ = Village.objects.get_or_create(name='Dadar West', defaults={'taluka': dadar_t})
        v4, _ = Village.objects.get_or_create(name='Khadki', defaults={'taluka': haveli})
        v5, _ = Village.objects.get_or_create(name='Rohini Sector 5', defaults={'taluka': rohini_t})
        v6, _ = Village.objects.get_or_create(name='Bagalur', defaults={'taluka': yelahanka})

        bjp, _ = Party.objects.get_or_create(name='Bharatiya Janata Party', defaults={'abbreviation': 'BJP', 'symbol': '🌸', 'color': '#FF9933'})
        inc, _ = Party.objects.get_or_create(name='Indian National Congress', defaults={'abbreviation': 'INC', 'symbol': '✋', 'color': '#138808'})
        aap, _ = Party.objects.get_or_create(name='Aam Aadmi Party', defaults={'abbreviation': 'AAP', 'symbol': '🧹', 'color': '#1a6eb5'})
        ss, _ = Party.objects.get_or_create(name='Shiv Sena UBT', defaults={'abbreviation': 'SS', 'symbol': '🏹', 'color': '#e60000'})

        Candidate.objects.get_or_create(full_name='Ramesh Sharma', defaults={'party': bjp, 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'manifesto': 'Better roads, clean water, and digital education.'})
        Candidate.objects.get_or_create(full_name='Priya Mehta', defaults={'party': inc, 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'manifesto': 'Women empowerment and healthcare reform.'})
        Candidate.objects.get_or_create(full_name='Suresh Patil', defaults={'party': ss, 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'manifesto': 'Maharashtra first - local farmers and workers.'})
        Candidate.objects.get_or_create(full_name='Anjali Desai', defaults={'party': inc, 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v2, 'manifesto': 'Coastal protection and fishermen rights.'})
        Candidate.objects.get_or_create(full_name='Vikram Joshi', defaults={'party': bjp, 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v2, 'manifesto': 'Tourism development and smart city.'})
        Candidate.objects.get_or_create(full_name='Anil Kumar', defaults={'party': bjp, 'state': dl, 'district': north_delhi, 'taluka': rohini_t, 'village': v5, 'manifesto': 'Delhi safety and metro expansion.'})
        Candidate.objects.get_or_create(full_name='Manpreet Singh', defaults={'party': aap, 'state': dl, 'district': north_delhi, 'taluka': rohini_t, 'village': v5, 'manifesto': 'Free education, electricity, and water.'})
        Candidate.objects.get_or_create(full_name='Reena Gupta', defaults={'party': inc, 'state': dl, 'district': north_delhi, 'taluka': rohini_t, 'village': v5, 'manifesto': 'Healthcare clinics and women safety.'})

        voters_data = [
            {'full_name': 'Aarav Kapoor', 'date_of_birth': date(1990, 3, 15), 'gender': 'M', 'aadhar_number': '123456789012', 'pan_number': 'ABCDE1234F', 'voter_id': 'MH1234567', 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'address': '12 Sai Nagar Andheri East', 'phone': '9876543210'},
            {'full_name': 'Sneha Kulkarni', 'date_of_birth': date(1985, 7, 22), 'gender': 'F', 'aadhar_number': '234567890123', 'pan_number': 'BCDFE2345G', 'voter_id': 'MH2345678', 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'address': '45 Rose Garden Andheri East', 'phone': '9765432109'},
            {'full_name': 'Rahul Sharma', 'date_of_birth': date(1992, 11, 5), 'gender': 'M', 'aadhar_number': '345678901234', 'pan_number': 'CDEFG3456H', 'voter_id': 'MH3456789', 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v1, 'address': '7 Laxmi Building Andheri East', 'phone': '9654321098'},
            {'full_name': 'Kavya Nair', 'date_of_birth': date(1988, 6, 10), 'gender': 'F', 'aadhar_number': '456789012345', 'pan_number': 'DEFGH4567I', 'voter_id': 'MH4567890', 'state': mh, 'district': mumbai, 'taluka': andheri_t, 'village': v2, 'address': '22 Fishermen Colony Versova', 'phone': '9543210987'},
            {'full_name': 'Sanjay Verma', 'date_of_birth': date(1975, 4, 18), 'gender': 'M', 'aadhar_number': '567890123456', 'pan_number': 'EFGHI5678J', 'voter_id': 'DL5678901', 'state': dl, 'district': north_delhi, 'taluka': rohini_t, 'village': v5, 'address': 'H-14 Rohini Sector 5 Delhi', 'phone': '9432109876'},
            {'full_name': 'Pooja Yadav', 'date_of_birth': date(1995, 9, 28), 'gender': 'F', 'aadhar_number': '678901234567', 'pan_number': 'FGHIJ6789K', 'voter_id': 'DL6789012', 'state': dl, 'district': north_delhi, 'taluka': rohini_t, 'village': v5, 'address': 'A-5 Block F Rohini Delhi', 'phone': '9321098765'},
        ]

        for vd in voters_data:
            Voter.objects.get_or_create(aadhar_number=vd['aadhar_number'], defaults=vd)

        self.stdout.write(self.style.SUCCESS('Data seeded! Test credentials printed below.'))
        creds = [
            ('Aarav Kapoor - Andheri East MH', '123456789012', 'ABCDE1234F', 'MH1234567'),
            ('Sneha Kulkarni - Andheri East MH', '234567890123', 'BCDFE2345G', 'MH2345678'),
            ('Rahul Sharma - Andheri East MH', '345678901234', 'CDEFG3456H', 'MH3456789'),
            ('Kavya Nair - Versova MH', '456789012345', 'DEFGH4567I', 'MH4567890'),
            ('Sanjay Verma - Rohini Delhi', '567890123456', 'EFGHI5678J', 'DL5678901'),
            ('Pooja Yadav - Rohini Delhi', '678901234567', 'FGHIJ6789K', 'DL6789012'),
        ]
        for name, a, p, v in creds:
            self.stdout.write(f'  {name}: Aadhar={a} PAN={p} VoterID={v}')
