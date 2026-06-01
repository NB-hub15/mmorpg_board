from django import forms
from .models import Post
from .models import Reply


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'category']

class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['text']