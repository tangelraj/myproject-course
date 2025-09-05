from django.views.generic import ListView, DetailView, CreateView, FormView
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.conf import settings
from .models import Course, Enrollment, AssignmentSubmission
from .forms import AssignmentSubmissionForm, EnrollmentForm
from .models import Course
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views.generic import ListView, DetailView
from django.contrib.auth.decorators import login_required

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('course_list')  # after register go to courses
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    # create enrollment if not already enrolled
    Enrollment.objects.get_or_create(student=request.user.studentprofile, course=course)
    return redirect('course_detail', pk=course.id)

class CourseListView(ListView):
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        qs = super().get_queryset()
        dept = self.request.GET.get('department')
        if dept:
            qs = qs.filter(department=dept)
        return qs
    
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': courses})

class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['enrolled'] = False
        if self.request.user.is_authenticated:
            ctx['enrolled'] = Enrollment.objects.filter(course=self.object, student=self.request.user, active=True).exists()
        return ctx

class EnrollmentView(LoginRequiredMixin, FormView):
    form_class = EnrollmentForm
    success_url = reverse_lazy('courses:course_list')

    def form_valid(self, form):
        course = get_object_or_404(Course, pk=form.cleaned_data['course_id'])
        Enrollment.objects.get_or_create(student=self.request.user, course=course)
        return super().form_valid(form)

class AssignmentCreateView(LoginRequiredMixin, CreateView):
    model = AssignmentSubmission
    form_class = AssignmentSubmissionForm
    template_name = 'courses/assignment_form.html'

    def form_valid(self, form):
        form.instance.student = self.request.user
        form.instance.course = get_object_or_404(Course, pk=self.kwargs['course_pk'])
        return super().form_valid(form)

class InstructorRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

class GradeSubmissionView(InstructorRequiredMixin, LoginRequiredMixin, FormView):
    template_name = 'courses/grade_form.html'

    def post(self, request, pk):
        sub = get_object_or_404(AssignmentSubmission, pk=pk)
        sub.marks = request.POST['marks']
        sub.feedback = request.POST['feedback']
        sub.graded = True
        sub.save()
        send_mail(
            f'Graded: {sub.course.title}',
            f'Marks: {sub.marks}\\nFeedback: {sub.feedback}',
            settings.DEFAULT_FROM_EMAIL,
            [sub.student.email],
            fail_silently=True
        )
        return redirect(sub.course.get_absolute_url())
