from django import forms
from .models import AssignmentSubmission

class EnrollmentForm(forms.Form):
    course_id = forms.IntegerField(widget=forms.HiddenInput)

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['file']

    def clean_file(self):
        f = self.cleaned_data.get('file')
        if f.content_type != 'application/pdf':
            raise forms.ValidationError("Only PDF files allowed.")
        return f
