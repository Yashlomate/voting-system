import json
import re
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum, Count
from django.utils import timezone

from .models import (
    Voter, Candidate, VoteRecord, VerificationLog,
    State, District, Taluka, Village, Party
)


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


def home(request):
    total_voters = Voter.objects.count()
    total_voted = Voter.objects.filter(has_voted=True).count()
    total_candidates = Candidate.objects.filter(is_active=True).count()
    states = State.objects.all()
    return render(request, 'voting/home.html', {
        'total_voters': total_voters,
        'total_voted': total_voted,
        'total_candidates': total_candidates,
        'states': states,
        'turnout_percent': round((total_voted / total_voters * 100), 1) if total_voters > 0 else 0,
    })


def verify_voter(request):
    if request.method == 'GET':
        return render(request, 'voting/verify.html')

    if request.method == 'POST':
        aadhar = request.POST.get('aadhar', '').strip().replace(' ', '')
        pan = request.POST.get('pan', '').strip().upper()
        voter_id = request.POST.get('voter_id', '').strip().upper()
        ip = get_client_ip(request)

        errors = []

        # Format validations
        if not re.match(r'^\d{12}$', aadhar):
            errors.append('Aadhar number must be exactly 12 digits.')
        if not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]$', pan):
            errors.append('PAN must be in format: ABCDE1234F')
        if not re.match(r'^[A-Z]{3}[0-9]{7}$', voter_id):
            errors.append('Voter ID must be in format: ABC1234567')

        if errors:
            VerificationLog.objects.create(
                aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
                status='FAILED_VOTER', message='; '.join(errors), ip_address=ip
            )
            return render(request, 'voting/verify.html', {'errors': errors})

        # Check Aadhar
        try:
            voter_by_aadhar = Voter.objects.get(aadhar_number=aadhar)
        except Voter.DoesNotExist:
            VerificationLog.objects.create(
                aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
                status='FAILED_AADHAR', message='Aadhar number not found in database.', ip_address=ip
            )
            return render(request, 'voting/verify.html', {
                'errors': ['Aadhar number not found in the voter database. Please check the number.']
            })

        # Check PAN
        if voter_by_aadhar.pan_number != pan:
            VerificationLog.objects.create(
                aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
                status='FAILED_PAN', message='PAN does not match Aadhar.', ip_address=ip
            )
            return render(request, 'voting/verify.html', {
                'errors': ['PAN number does not match the Aadhar provided.']
            })

        # Check Voter ID
        if voter_by_aadhar.voter_id != voter_id:
            VerificationLog.objects.create(
                aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
                status='FAILED_VOTER', message='Voter ID does not match.', ip_address=ip
            )
            return render(request, 'voting/verify.html', {
                'errors': ['Voter ID does not match the provided documents.']
            })

        voter = voter_by_aadhar

        if not voter.is_verified:
            return render(request, 'voting/verify.html', {
                'errors': ['Your voter registration is not verified. Please contact election office.']
            })

        if voter.has_voted:
            VerificationLog.objects.create(
                aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
                status='ALREADY_VOTED', message='Voter has already cast vote.', ip_address=ip
            )
            return render(request, 'voting/already_voted.html', {'voter': voter})

        VerificationLog.objects.create(
            aadhar_number=aadhar, pan_number=pan, voter_id=voter_id,
            status='SUCCESS', message='Verification successful.', ip_address=ip
        )

        request.session['verified_voter_id'] = voter.id
        request.session['verification_time'] = timezone.now().isoformat()
        return redirect('cast_vote')


def cast_vote(request):
    voter_id = request.session.get('verified_voter_id')
    if not voter_id:
        return redirect('verify_voter')

    voter = get_object_or_404(Voter, id=voter_id)

    if voter.has_voted:
        return redirect('already_voted_page')

    # Get candidates for voter's location
    candidates = Candidate.objects.filter(
        state=voter.state,
        district=voter.district,
        taluka=voter.taluka,
        village=voter.village,
        is_active=True
    ).select_related('party')

    if request.method == 'POST':
        candidate_id = request.POST.get('candidate_id')

        if not candidate_id:
            return render(request, 'voting/cast_vote.html', {
                'voter': voter,
                'candidates': candidates,
                'error': 'Please select a candidate before submitting.'
            })

        try:
            candidate = Candidate.objects.get(
                id=candidate_id,
                state=voter.state,
                district=voter.district,
                taluka=voter.taluka,
                village=voter.village,
                is_active=True
            )
        except Candidate.DoesNotExist:
            return render(request, 'voting/cast_vote.html', {
                'voter': voter,
                'candidates': candidates,
                'error': 'Invalid candidate selection.'
            })

        # Cast vote atomically
        from django.db import transaction
        with transaction.atomic():
            VoteRecord.objects.create(
                voter=voter,
                candidate=candidate,
                location_state=voter.state,
                location_district=voter.district,
                location_taluka=voter.taluka,
                location_village=voter.village,
            )
            candidate.vote_count += 1
            candidate.save()
            voter.has_voted = True
            voter.save()

        del request.session['verified_voter_id']
        request.session['voted_candidate'] = candidate.full_name
        request.session['voted_party'] = candidate.party.name
        return redirect('vote_success')

    return render(request, 'voting/cast_vote.html', {
        'voter': voter,
        'candidates': candidates,
    })


def vote_success(request):
    candidate_name = request.session.pop('voted_candidate', None)
    party_name = request.session.pop('voted_party', None)
    if not candidate_name:
        return redirect('home')
    return render(request, 'voting/vote_success.html', {
        'candidate_name': candidate_name,
        'party_name': party_name,
    })


def already_voted_page(request):
    return render(request, 'voting/already_voted.html', {})


def live_results(request):
    states = State.objects.all()
    selected_state_id = request.GET.get('state')
    selected_district_id = request.GET.get('district')
    selected_taluka_id = request.GET.get('taluka')
    selected_village_id = request.GET.get('village')

    candidates = Candidate.objects.filter(is_active=True).select_related('party', 'state', 'district', 'taluka', 'village')

    if selected_state_id:
        candidates = candidates.filter(state_id=selected_state_id)
    if selected_district_id:
        candidates = candidates.filter(district_id=selected_district_id)
    if selected_taluka_id:
        candidates = candidates.filter(taluka_id=selected_taluka_id)
    if selected_village_id:
        candidates = candidates.filter(village_id=selected_village_id)

    candidates = candidates.order_by('-vote_count')

    total_votes = candidates.aggregate(total=Sum('vote_count'))['total'] or 0

    state_stats = []
    for state in State.objects.all():
        state_candidates = Candidate.objects.filter(state=state, is_active=True)
        state_votes = state_candidates.aggregate(total=Sum('vote_count'))['total'] or 0
        state_voters = Voter.objects.filter(state=state)
        state_stats.append({
            'state': state,
            'total_votes': state_votes,
            'total_voters': state_voters.count(),
            'voted': state_voters.filter(has_voted=True).count(),
        })

    districts = District.objects.filter(state_id=selected_state_id) if selected_state_id else District.objects.none()
    talukas = Taluka.objects.filter(district_id=selected_district_id) if selected_district_id else Taluka.objects.none()
    villages = Village.objects.filter(taluka_id=selected_taluka_id) if selected_taluka_id else Village.objects.none()

    return render(request, 'voting/results.html', {
        'candidates': candidates,
        'total_votes': total_votes,
        'states': states,
        'districts': districts,
        'talukas': talukas,
        'villages': villages,
        'state_stats': state_stats,
        'selected_state_id': selected_state_id,
        'selected_district_id': selected_district_id,
        'selected_taluka_id': selected_taluka_id,
        'selected_village_id': selected_village_id,
    })


# ---- AJAX endpoints ----

def api_vote_counts(request):
    """Live vote count API"""
    candidates = Candidate.objects.filter(is_active=True).select_related('party', 'village')
    state_id = request.GET.get('state')
    district_id = request.GET.get('district')
    taluka_id = request.GET.get('taluka')
    village_id = request.GET.get('village')

    if state_id:
        candidates = candidates.filter(state_id=state_id)
    if district_id:
        candidates = candidates.filter(district_id=district_id)
    if taluka_id:
        candidates = candidates.filter(taluka_id=taluka_id)
    if village_id:
        candidates = candidates.filter(village_id=village_id)

    data = [{
        'id': c.id,
        'name': c.full_name,
        'party': c.party.name,
        'party_abbr': c.party.abbreviation,
        'color': c.party.color,
        'votes': c.vote_count,
        'village': c.village.name,
    } for c in candidates.order_by('-vote_count')]

    total_voters = Voter.objects.count()
    total_voted = Voter.objects.filter(has_voted=True).count()

    return JsonResponse({
        'candidates': data,
        'total_votes': sum(c['votes'] for c in data),
        'total_voters': total_voters,
        'total_voted': total_voted,
        'timestamp': timezone.now().isoformat(),
    })


def api_get_districts(request):
    state_id = request.GET.get('state_id')
    districts = District.objects.filter(state_id=state_id).values('id', 'name')
    return JsonResponse({'districts': list(districts)})


def api_get_talukas(request):
    district_id = request.GET.get('district_id')
    talukas = Taluka.objects.filter(district_id=district_id).values('id', 'name')
    return JsonResponse({'talukas': list(talukas)})


def api_get_villages(request):
    taluka_id = request.GET.get('taluka_id')
    villages = Village.objects.filter(taluka_id=taluka_id).values('id', 'name')
    return JsonResponse({'villages': list(villages)})


def admin_dashboard(request):
    total_voters = Voter.objects.count()
    total_voted = Voter.objects.filter(has_voted=True).count()
    total_candidates = Candidate.objects.filter(is_active=True).count()
    total_votes = VoteRecord.objects.count()
    recent_votes = VoteRecord.objects.select_related(
        'voter', 'candidate', 'candidate__party', 'location_village'
    ).order_by('-timestamp')[:20]

    return render(request, 'voting/admin_dashboard.html', {
        'total_voters': total_voters,
        'total_voted': total_voted,
        'total_candidates': total_candidates,
        'total_votes': total_votes,
        'recent_votes': recent_votes,
        'turnout': round((total_voted / total_voters * 100), 1) if total_voters > 0 else 0,
    })
