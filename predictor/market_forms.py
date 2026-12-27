from django import forms
from django.core.validators import FileExtensionValidator
from PIL import Image
from .models import CarListing
from django.core.exceptions import ValidationError


class CarListingForm(forms.ModelForm):
    class Meta:
        model = CarListing

        fields = [
            'brand',
            'car_model',
            'model_year',
            'mileage',
            'fuel_type',
            'transmission',
            'price',
            'location',
            'condition',
            'image',
            'description',
        ]

        labels = {
            'image': 'Cover image',
        }

        widgets = {
            'image': forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'model_year': forms.NumberInput(attrs={'min': 1950}),
            'mileage': forms.NumberInput(attrs={'min': 0}),
            'price': forms.NumberInput(attrs={'min': 0, 'step': '0.01'}),
        }

    def clean_model_year(self):
        from django.utils import timezone
        year = self.cleaned_data['model_year']
        if year < 1950 or year > timezone.now().year + 1:
            raise forms.ValidationError('Enter a valid model year.')
        return year


class MultiplePhotoInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def clean(self, data, initial=None):
        if isinstance(data, (list, tuple)):
            return [super(MultipleFileField, self).clean(item, initial) for item in data]
        return super().clean(data, initial)


class CarPhotosForm(forms.Form):
    photos = MultipleFileField(
        required=False,
        widget=MultiplePhotoInput(attrs={
            'multiple': True, 'accept': 'image/jpeg,image/png,image/webp',
            'id': 'id_photos',
        }),
        help_text='Add up to 10 photos (JPG, PNG or WEBP). Maximum 5 MB per photo.',
    )

    def clean_photos(self):
        files = self.files.getlist('photos')
        if len(files) > 10:
            raise forms.ValidationError('You can upload a maximum of 10 photos.')
        allowed = {'image/jpeg', 'image/png', 'image/webp'}
        for uploaded in files:
            if uploaded.content_type not in allowed:
                raise forms.ValidationError('Only JPG, PNG and WEBP images are accepted.')
            if uploaded.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Each photo must be 5 MB or smaller.')
            try:
                uploaded.seek(0)
                with Image.open(uploaded) as image:
                    if image.format not in {'JPEG', 'PNG', 'WEBP'}:
                        raise forms.ValidationError('Only JPG, PNG and WEBP images are accepted.')
                    image.verify()
                uploaded.seek(0)
            except forms.ValidationError:
                raise
            except Exception:
                raise forms.ValidationError('One of the uploaded files is not a valid image.')
        return files