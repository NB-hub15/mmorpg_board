from django.views.generic import ListView, DetailView, TemplateView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from django.views import View
from django.core.mail import send_mail
from .models import Post, Reply
from .forms import PostForm, ReplyForm
from .filters import ReplyFilter


class PostDetail(DetailView):
    model = Post
    template_name = 'post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reply_form'] = ReplyForm()
        return context


class IndexView(LoginRequiredMixin, TemplateView):
    template_name = 'index.html'


class PostList(ListView):
    model = Post
    template_name = 'post_list.html'
    context_object_name = 'posts'
    ordering = ['-created_at']


class PostCreate(CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'
    success_url = reverse_lazy('post_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdate(UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'
    success_url = reverse_lazy('post_list')


class PostDelete(DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('post_list')


class ReplyCreate(View):
    def post(self, request, pk):
        post = Post.objects.get(pk=pk)
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.post = post
            reply.author = request.user
            reply.save()
        return redirect('post_detail', pk=pk)


class MyRepliesView(LoginRequiredMixin, ListView):
    model = Reply
    template_name = 'my_replies.html'
    context_object_name = 'replies'

    def get_queryset(self):
        return Reply.objects.filter(post__author=self.request.user).order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        self.filterset = ReplyFilter(self.request.GET, queryset=self.get_queryset(), user=self.request.user)
        context['replies'] = self.filterset.qs
        context['filter'] = self.filterset
        return context


class ReplyAccept(UpdateView):
    model = Reply
    fields = []
    template_name = 'reply_accept_confirm.html'

    def form_valid(self, form):
        self.object.accepted = True
        self.object.save()

        send_mail(
            subject=f'Ваш отклик принят!',
            message=f'Ваш отклик на объявление "{self.object.post.title}" был принят автором.',
            from_email=None,
            recipient_list=[self.object.author.email],
            fail_silently=True,
        )

        return redirect('my_replies')


class ReplyDelete(DeleteView):
    model = Reply
    template_name = 'reply_confirm_delete.html'
    success_url = reverse_lazy('my_replies')