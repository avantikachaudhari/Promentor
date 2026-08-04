from django.db import models

# Create your models here.

class Student(models.Model):
    name = models.CharField(max_length=100, default='Unknown')
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)  # Note: In production, use proper password hashing
    email = models.EmailField(unique=True)
    contact_no = models.CharField(max_length=15)
    education_detail = models.TextField()

    def __str__(self):
        return self.username

class Certificate(models.Model):
    expert = models.ForeignKey('Expert', on_delete=models.CASCADE, related_name='certificates')
    image = models.ImageField(upload_to='certificates/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Certificate for {self.expert.username}"

class Expert(models.Model):
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)  # Note: In production, use proper password hashing
    email = models.EmailField(unique=True)
    contact_no = models.CharField(max_length=15)
    education_detail = models.TextField()
    experience = models.TextField()
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    new_achievement = models.TextField(blank=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    session_schedule = models.TextField(blank=True)

    def __str__(self):
        return self.username


class Booking(models.Model):
    MEETING_CHOICES = [
        ('google_meet', 'Google Meet'),
        ('zoom', 'Zoom'),
    ]
    expert = models.ForeignKey(Expert, on_delete=models.CASCADE, related_name='bookings')
    name = models.CharField(max_length=200)
    email = models.EmailField()
    preferred_datetime = models.CharField(max_length=200, blank=True)
    meeting_type = models.CharField(max_length=20, choices=MEETING_CHOICES, default='google_meet')
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, default='requested')
    join_link = models.URLField(blank=True)
    confirmed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Booking for {self.expert.username} by {self.name} on {self.preferred_datetime}"


class Feedback(models.Model):
    RATING_CHOICES = [
        (5, '5 — Excellent'),
        (4, '4 — Very Good'),
        (3, '3 — Good'),
        (2, '2 — Fair'),
        (1, '1 — Poor'),
    ]
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='feedbacks')
    name = models.CharField(max_length=200)
    email = models.EmailField()
    rating = models.IntegerField(choices=RATING_CHOICES)
    comments = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for {self.booking.expert.username} by {self.name}: {self.rating}"
