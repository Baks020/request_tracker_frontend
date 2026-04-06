from django import forms


class TicketForm(forms.Form):
    title = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            "placeholder": "Short, descriptive title",
            "class": "form-control",
        }),
    )

    description = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 5,
            "class": "form-control",
        })
    )

    priority = forms.ChoiceField(
        choices=[
            ("Low", "Low"),
            ("Medium", "Medium"),
            ("High", "High"),
        ],
        widget=forms.Select(attrs={"class": "form-control"}),
    )

    queue = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Team / Queue",
    )

    assigned_to = forms.ChoiceField(
        required=False,
        choices=[],
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Assign to",
    )

    tags = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "bug, ui, backend (comma-separated)",
            "class": "form-control",
        }),
        help_text="Separate tags with commas.",
    )

    def __init__(self, *args, queues=None, users=None, **kwargs):
        super().__init__(*args, **kwargs)

        if queues:
            self.fields["queue"].choices = [
                (q["id"], q["Name"]) for q in queues
            ]

        if users:
            self.fields["assigned_to"].choices = [
                ("", "— Unassigned —")
            ] + [(u["id"], u["Name"]) for u in users]