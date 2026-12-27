"""One shot, as the studio plans it."""

from __future__ import annotations

from django import forms
from django.db.models import Q

from apps.clients.forms import _style
from apps.composer.models import Post
from apps.shoots import services
from apps.shoots.models import Shot


class ShotForm(forms.ModelForm):
    class Meta:
        model = Shot
        fields = [
            "kind",
            "description",
            "post",
            "script",
            "who",
            "later",
            "framing",
            "movement",
            "orientation",
            "slow_motion",
            "location",
            "needs",
            "minutes",
            "seconds",
            "priority",
            "notes",
        ]
        widgets = {
            "kind": forms.RadioSelect,
            "description": forms.Textarea(attrs={"rows": 2, "placeholder": "Overhead of the brunch platter"}),
            "script": forms.Textarea(attrs={"rows": 5}),
            "notes": forms.Textarea(attrs={"rows": 2}),
            "location": forms.TextInput(attrs={"list": "shot-places"}),
            "who": forms.TextInput(attrs={"list": "shot-people"}),
            "needs": forms.TextInput(attrs={"placeholder": "Copper pot, linen, 50 mm lens"}),
            "minutes": forms.NumberInput(attrs={"min": 1, "max": 600}),
            "seconds": forms.NumberInput(attrs={"min": 1, "max": 3600}),
        }
        labels = {
            "kind": "Type",
            "description": "What we film",
            "post": "For",
            "script": "What is said",
            "who": "Who",
            "later": "Record it after the shoot",
            "location": "Where",
            "needs": "Props and gear",
            "minutes": "Minutes to film",
            "seconds": "Clip length, seconds",
            "notes": "Notes for the crew",
        }

    def __init__(self, *args, shoot, **kwargs):
        super().__init__(*args, **kwargs)
        listed = shoot.shots.exclude(post=None).values("post_id")
        wanted = list(services.candidate_posts(shoot).values_list("id", flat=True))
        self.fields["post"].queryset = Post.objects.filter(workspace_id=shoot.workspace_id).filter(
            Q(id__in=listed) | Q(id__in=wanted)
        )
        self.fields["post"].label_from_instance = lambda p: (p.title or p.caption or "Untitled post")[:70]
        self.fields["post"].empty_label = "No post"
        self.fields["kind"].choices = Shot.Kind.choices
        self.fields["priority"].required = False
        self.fields["description"].max_length = None  # several lines add several shots; each is cut to 300
        self.fields["description"].widget.attrs.pop("maxlength", None)
        _style(self)
        self.fields["kind"].widget.attrs.pop("class", None)

    def clean_priority(self):
        return self.cleaned_data["priority"] or Shot.Priority.MUST

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("kind") in (Shot.Kind.VOICE, Shot.Kind.SOUND):  # nothing to frame
            cleaned.update(framing="", movement="", orientation="", slow_motion=False)
        if cleaned.get("kind") not in (Shot.Kind.VOICE, Shot.Kind.SOUND):
            cleaned["later"] = False
        return cleaned

    def lines(self) -> list[str]:
        return [line.strip()[:300] for line in self.cleaned_data["description"].splitlines() if line.strip()]
