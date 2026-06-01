import django_filters
from .models import Reply


class ReplyFilter(django_filters.FilterSet):
    post = django_filters.ModelChoiceFilter(
        queryset=None,
        label='Объявление'
    )

    class Meta:
        model = Reply
        fields = ['post']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.filters['post'].queryset = user.posts.all()