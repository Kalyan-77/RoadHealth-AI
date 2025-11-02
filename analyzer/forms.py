from django import forms
from .models import RoadImage

class RoadImageForm(forms.ModelForm):
    class Meta:
        model = RoadImage
        fields = ['image']
