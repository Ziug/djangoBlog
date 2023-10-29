from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.views.generic import (
    ListView,
    DetailView,
    CreateView, UpdateView, DeleteView,)
from .models import Post


# posts = [
#     {
#         'author': 'John Trump',
#         'title': 'Blog post 2',
#         'content': 'Second post',
#         'date_posted': 'September 11, 2023'
#     }
# ]


def home(request):
    context = {'posts': Post.objects.all()}
    return render(request, 'blog/home.html', context)


class PostListView(ListView):
    model = Post
    
    def get_queryset(self):
        posts = super().get_queryset()

        for post in posts:
            lines = post.content.split("\n")
            lines = [line.strip() for line in lines]

            # Remove consecutive blank lines
            collapsed_lines = []
            consecutive_blank_lines = 0


            for line in lines:
                if line == "":
                    consecutive_blank_lines += 2
                    if consecutive_blank_lines <= 2:
                        collapsed_lines.append(line)
                else:
                    consecutive_blank_lines = 0
                    collapsed_lines.append(line)

            post.content = "\n".join(collapsed_lines)
            post.save()

        return posts

    template_name = 'blog/home.html'
    # PostListView ищет Template у которого название =
    # <приложение(blog)>/<модель указанная в её классе>_<тип вида указанный при инициализации класса (ListView, значит list).html>
    context_object_name = 'posts'  # В функции home мы проходим циклом по переменной названой нами posts, но в классах она названа object_list, поэтому тут мы указываем имя переменной
    ordering = ['-date_posted']  # сортируем посты по дате новые -> старые (если убрать минус, то сортировка будет начинаться со старых)
    paginate_by = 5  # здесь мы ставим ограничение на кол-во постов на страницу (5 постов в данном случае)

class UserPostListView(ListView):
    model = Post
    
    def get_queryset(self):
        user=get_object_or_404(User, username=self.kwargs.get('username'))
        return Post.objects.filter(author=user).order_by('-date_posted')

    template_name = 'blog/user_post.html'
    # PostListView ищет Template у которого название =
    # <приложение(blog)>/<модель указанная в её классе>_<тип вида указанный при инициализации класса (ListView, значит list).html>
    context_object_name = 'posts'  # сортируем посты по дате новые -> старые (если убрать минус, то сортировка будет начинаться со старых)
    paginate_by = 5


class PostDetailView(DetailView):
    model = Post


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ['title', 'content']

    def form_valid(self, form):  # до того как юзер создаст пост, он станет его автором (яхз как по другому объяснит:) )
        form.instance.author = self.request.user
        return super().form_valid(form)

    # чтобы этот код заработал, пользователя нужно перекинуть куда-то после его создания, код для этого находиться в models.py


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin,
                     UpdateView):  # для этого класса нужен template = post_form.html
    model = Post
    fields = ['title', 'content']

    def form_valid(self, form):  # до того как юзер создаст пост, он станет его автором (яхз как по другому объяснит:) )
        form.instance.author = self.request.user
        return super().form_valid(form)

    def test_func(self):
        post = self.get_object()
        if self.request.user == post.author:
            return True
        return False


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):  # для этого класса post_confirm_delete.html
    model = Post
    success_url = '/'

    def test_func(self):
        post = self.get_object()
        if self.request.user == post.author:
            return True
        return False


def about(request):
    return render(request, 'blog/about.html', {'title': 'About'})
