from django.db import models
from django.utils import timezone


class State(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class District(models.Model):
    name = models.CharField(max_length=100)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='districts')

    def __str__(self):
        return f"{self.name}, {self.state.name}"

    class Meta:
        ordering = ['name']
        unique_together = ['name', 'state']


class Taluka(models.Model):
    name = models.CharField(max_length=100)
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='talukas')

    def __str__(self):
        return f"{self.name}, {self.district.name}"

    class Meta:
        ordering = ['name']


class Village(models.Model):
    name = models.CharField(max_length=100)
    taluka = models.ForeignKey(Taluka, on_delete=models.CASCADE, related_name='villages')

    def __str__(self):
        return f"{self.name}, {self.taluka.name}"

    class Meta:
        ordering = ['name']


class Voter(models.Model):
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]

    full_name = models.CharField(max_length=200)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    
    # Document IDs
    aadhar_number = models.CharField(max_length=12, unique=True)
    pan_number = models.CharField(max_length=10, unique=True)
    voter_id = models.CharField(max_length=10, unique=True)
    
    # Location
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    taluka = models.ForeignKey(Taluka, on_delete=models.CASCADE)
    village = models.ForeignKey(Village, on_delete=models.CASCADE)
    
    address = models.TextField()
    phone = models.CharField(max_length=10)
    email = models.EmailField(blank=True)
    
    # Status
    is_verified = models.BooleanField(default=True)
    has_voted = models.BooleanField(default=False)
    registration_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.voter_id}"

    class Meta:
        ordering = ['full_name']


class Party(models.Model):
    name = models.CharField(max_length=200, unique=True)
    abbreviation = models.CharField(max_length=20)
    symbol = models.CharField(max_length=100, default='🗳️')
    color = models.CharField(max_length=7, default='#3498db')
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Parties'
        ordering = ['name']


class Candidate(models.Model):
    full_name = models.CharField(max_length=200)
    party = models.ForeignKey(Party, on_delete=models.CASCADE, related_name='candidates')
    state = models.ForeignKey(State, on_delete=models.CASCADE)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    taluka = models.ForeignKey(Taluka, on_delete=models.CASCADE)
    village = models.ForeignKey(Village, on_delete=models.CASCADE)
    manifesto = models.TextField(blank=True)
    vote_count = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.full_name} ({self.party.abbreviation}) - {self.village}"

    class Meta:
        ordering = ['village', '-vote_count']


class VoteRecord(models.Model):
    voter = models.OneToOneField(Voter, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(default=timezone.now)
    location_state = models.ForeignKey(State, on_delete=models.CASCADE)
    location_district = models.ForeignKey(District, on_delete=models.CASCADE)
    location_taluka = models.ForeignKey(Taluka, on_delete=models.CASCADE)
    location_village = models.ForeignKey(Village, on_delete=models.CASCADE)

    def __str__(self):
        return f"Vote by {self.voter.full_name} at {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']


class VerificationLog(models.Model):
    STATUS_CHOICES = [
        ('SUCCESS', 'Verification Successful'),
        ('FAILED_AADHAR', 'Invalid Aadhar'),
        ('FAILED_PAN', 'Invalid PAN'),
        ('FAILED_VOTER', 'Invalid Voter ID'),
        ('ALREADY_VOTED', 'Already Voted'),
        ('MISMATCH', 'Document Mismatch'),
    ]

    aadhar_number = models.CharField(max_length=12)
    pan_number = models.CharField(max_length=10)
    voter_id = models.CharField(max_length=10)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.voter_id} - {self.status} at {self.timestamp}"
