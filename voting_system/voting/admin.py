from django.contrib import admin
from .models import State, District, Taluka, Village, Voter, Party, Candidate, VoteRecord, VerificationLog


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['name', 'state']
    list_filter = ['state']


@admin.register(Taluka)
class TalukaAdmin(admin.ModelAdmin):
    list_display = ['name', 'district']
    list_filter = ['district__state', 'district']


@admin.register(Village)
class VillageAdmin(admin.ModelAdmin):
    list_display = ['name', 'taluka']
    list_filter = ['taluka__district__state', 'taluka__district', 'taluka']


@admin.register(Voter)
class VoterAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'voter_id', 'aadhar_number', 'state', 'district', 'taluka', 'village', 'has_voted']
    list_filter = ['state', 'district', 'has_voted', 'gender']
    search_fields = ['full_name', 'voter_id', 'aadhar_number', 'pan_number']


@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ['name', 'abbreviation', 'symbol', 'color']


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'party', 'state', 'district', 'taluka', 'village', 'vote_count', 'is_active']
    list_filter = ['state', 'district', 'party', 'is_active']
    search_fields = ['full_name']


@admin.register(VoteRecord)
class VoteRecordAdmin(admin.ModelAdmin):
    list_display = ['voter', 'candidate', 'timestamp', 'location_village']
    list_filter = ['location_state', 'location_district']
    readonly_fields = ['voter', 'candidate', 'timestamp']


@admin.register(VerificationLog)
class VerificationLogAdmin(admin.ModelAdmin):
    list_display = ['voter_id', 'aadhar_number', 'status', 'timestamp', 'ip_address']
    list_filter = ['status']
    readonly_fields = ['aadhar_number', 'pan_number', 'voter_id', 'status', 'message', 'timestamp', 'ip_address']
