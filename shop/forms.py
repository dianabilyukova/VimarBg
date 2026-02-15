from django import forms

class InquiryForm(forms.Form):
    name = forms.CharField(
        label="Име",
        max_length=80,
        widget=forms.TextInput(attrs={"class": "w-full rounded-xl border p-3", "placeholder": "Вашето име"})
    )
    phone = forms.CharField(
        label="Телефон",
        max_length=30,
        widget=forms.TextInput(attrs={"class": "w-full rounded-xl border p-3", "placeholder": "+359..."})
    )
    message = forms.CharField(
        label="Съобщение",
        max_length=1000,
        widget=forms.Textarea(attrs={"class": "w-full rounded-xl border p-3", "rows": 4, "placeholder": "Какво ви интересува?"})
    )
