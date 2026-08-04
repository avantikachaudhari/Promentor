from django.shortcuts import render, redirect
from .models import Student, Expert, Certificate, Booking, Feedback

def home(request):
    return render(request, 'home.html')

def student_login(request):
    return render(request, 'student_login.html')

def expert_login(request):
    return render(request, 'expert_login.html')

def student_signin(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        try:
            student = Student.objects.get(username=username, password=password)
            request.session['student_id'] = student.id
            return redirect('expert_list')
        except Student.DoesNotExist:
            return render(request, 'student_signin.html', {'error': 'Invalid credentials'})
    return render(request, 'student_signin.html')

def student_create(request):
    if request.method == 'POST':
        name = request.POST['name']
        username = request.POST['username']
        password = request.POST['password']
        email = request.POST['email']
        contact_no = request.POST['contact_no']
        education_detail = request.POST['education_detail']
        Student.objects.create(
            name=name,
            username=username,
            password=password,
            email=email,
            contact_no=contact_no,
            education_detail=education_detail
        )
        return render(request, 'student_create.html', {'message': 'Account created successfully!'})
    return render(request, 'student_create.html')

def expert_list(request):
    q = request.GET.get('q', '').strip()
    experts = Expert.objects.all()
    if q:
        experts = experts.filter(
            name__icontains=q
        )
    return render(request, 'expert_list.html', {'experts': experts, 'q': q})

def expert_signin(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        try:
            expert = Expert.objects.get(username=username, password=password)
            request.session['expert_id'] = expert.id
            return redirect('expert_profile')
        except Expert.DoesNotExist:
            return render(request, 'expert_signin.html', {'error': 'Invalid credentials'})
    return render(request, 'expert_signin.html')


def logout_view(request):
    request.session.pop('student_id', None)
    request.session.pop('expert_id', None)
    return redirect('home')


def expert_create(request):
    if request.method == 'POST':
        name = request.POST['name']
        username = request.POST['username']
        password = request.POST['password']
        email = request.POST['email']
        contact_no = request.POST['contact_no']
        education_detail = request.POST['education_detail']
        experience = request.POST['experience']
        Expert.objects.create(
            name=name,
            username=username,
            password=password,
            email=email,
            contact_no=contact_no,
            education_detail=education_detail,
            experience=experience
        )
        return render(request, 'expert_create.html', {'message': 'Account created successfully!'})
    return render(request, 'expert_create.html')

def expert_profile(request):
    expert_id = request.session.get('expert_id')
    if not expert_id:
        return redirect('expert_login')
    expert = Expert.objects.get(id=expert_id)
    if request.method == 'POST':
        expert.new_achievement = request.POST.get('new_achievement', '')
        expert.fee = request.POST.get('fee', None)
        expert.session_schedule = request.POST.get('session_schedule', '')
        if 'profile_image' in request.FILES:
            expert.profile_image = request.FILES['profile_image']
        expert.save()
        
        # Handle certificate uploads
        if 'certificates' in request.FILES:
            for cert_file in request.FILES.getlist('certificates'):
                Certificate.objects.create(expert=expert, image=cert_file)
        
        return render(request, 'expert_profile.html', {'expert': expert, 'message': 'Profile updated successfully!'})
    return render(request, 'expert_profile.html', {'expert': expert})

def expert_detail(request, expert_id):
    try:
        expert = Expert.objects.get(id=expert_id)
    except Expert.DoesNotExist:
        return redirect('expert_list')

    message = None
    if request.method == 'POST':
        # Booking submission
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        preferred_datetime = request.POST.get('preferred_datetime', '').strip()
        meeting_type = request.POST.get('meeting_type', 'google_meet')
        msg = request.POST.get('message', '').strip()
        if name and email:
            booking = Booking.objects.create(
                expert=expert,
                name=name,
                email=email,
                preferred_datetime=preferred_datetime,
                meeting_type=meeting_type,
                message=msg,
                status='confirmed'
            )

            # Generate a provisional join link
            import uuid
            if meeting_type == 'zoom':
                # Placeholder Zoom-like link; for real Zoom integration use Zoom API (JWT/OAuth)
                join = f"https://zoom.us/j/{uuid.uuid4().hex[:11]}"
            else:
                # Google Meet style code: xxx-xxxx-xxx
                parts = [uuid.uuid4().hex[:3], uuid.uuid4().hex[:4], uuid.uuid4().hex[:3]]
                join = f"https://meet.google.com/{parts[0]}-{parts[1]}-{parts[2]}"

            booking.join_link = join
            from django.utils import timezone
            booking.confirmed_at = timezone.now()
            booking.save()

            # Send confirmation emails (console backend in development)
            from django.core.mail import send_mail
            subject = f"Your booking with {expert.name} is confirmed"
            body = f"Hi {booking.name},\n\nYour booking with {expert.name} is confirmed.\nDate/Time: {booking.preferred_datetime}\nMeeting type: {booking.get_meeting_type_display()}\nJoin link: {booking.join_link}\n\nThe mentor will join as host.\n\nBest,\nPreMentor Team"
            send_mail(subject, body, 'no-reply@prementor.local', [booking.email])

            # Notify expert
            subject_exp = f"New booking: {booking.name}"
            body_exp = f"Hi {expert.name},\n\nYou have a new booking request.\nStudent: {booking.name} ({booking.email})\nDate/Time: {booking.preferred_datetime}\nMeeting type: {booking.get_meeting_type_display()}\nJoin link: {booking.join_link}\n\nPlease start the meeting as host at the scheduled time.\n\nBest,\nPreMentor Team"
            send_mail(subject_exp, body_exp, 'no-reply@prementor.local', [expert.email])

            return redirect('booking_confirm', booking_id=booking.id)
        else:
            message = 'Please provide your name and email to book.'

    # Load feedbacks for this expert (latest first)
    feedbacks = Feedback.objects.filter(booking__expert=expert).order_by('-submitted_at')

    return render(request, 'expert_detail.html', {'expert': expert, 'message': message, 'feedbacks': feedbacks})


def booking_confirm(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        return redirect('expert_list')
    return render(request, 'booking_confirm.html', {'booking': booking})




def booking_feedback(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        return redirect('expert_list')

    message = None
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        rating = request.POST.get('rating')
        comments = request.POST.get('comments', '').strip()
        if name and email and rating:
            feedback = Feedback.objects.create(
                booking=booking,
                name=name,
                email=email,
                rating=int(rating),
                comments=comments
            )

            # Email feedback to the expert
            from django.core.mail import send_mail
            subject = f"New feedback for your session with {booking.name}"
            body = f"Hi {booking.expert.name},\n\nYou received new feedback for booking {booking.id}:\n\nRating: {feedback.rating}\nComments: {feedback.comments}\nFrom: {feedback.name} ({feedback.email})\n\nBest,\nPreMentor Team"
            send_mail(subject, body, 'no-reply@prementor.local', [booking.expert.email])

            return redirect('feedback_confirm', feedback_id=feedback.id)
        else:
            message = 'Please provide name, email and rating.'

    return render(request, 'feedback_form.html', {'booking': booking, 'message': message})


def feedback_confirm(request, feedback_id):
    try:
        feedback = Feedback.objects.get(id=feedback_id)
    except Feedback.DoesNotExist:
        return redirect('expert_list')
    return render(request, 'feedback_confirm.html', {'feedback': feedback})


def about(request):
    """About page with information about PreMentor."""
    return render(request, 'about.html')


def contact(request):
    """Contact page - simple contact form that sends an email (console backend in dev)."""
    message = None
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        message_text = request.POST.get('message', '').strip()
        if name and email and message_text:
            from django.core.mail import send_mail
            subject = f"Contact request from {name}"
            body = f"From: {name} ({email})\n\n{message_text}"
            send_mail(subject, body, 'no-reply@prementor.local', ['info@prementor.com'])
            message = "Thank you — your message has been sent!"
        else:
            message = "Please fill all fields."
    return render(request, 'contact.html', {'message': message})
