from django import forms

from .models import EmployeeGroup

class CommentForm(forms.Form):
    title = forms.CharField(label="Title", max_length=100)
    body = forms.CharField(label="Comment", widget=forms.Textarea)
    name = forms.CharField(label="Name", max_length=50)
    email = forms.EmailField(label="Email")
    website = forms.URLField(label="Website", required=False)
    remember_me = forms.BooleanField(
        label="Save my name, email, and website in this browser for the next time I comment.",
        required=False)
 
from django import forms

class ChoiceCommentForm(forms.ModelForm):
    class Meta:
        model = None 
        fields = ['name', 'email', 'website', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
            'name': forms.TextInput(attrs={'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Your Email'}),
            'website': forms.TextInput(attrs={'placeholder': 'Your Website'}),
        }

    def __init__(self, *args, **kwargs):
        from .models import ChoiceComment 
        self._meta.model = ChoiceComment  
        super().__init__(*args, **kwargs)

