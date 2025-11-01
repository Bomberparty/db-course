from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import CustomUserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import UpdateView
from .forms import ProfileUpdateForm
from .models import CustomUser

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'auth_app/profile_edit.jinja'
    success_url = reverse_lazy('tickets:profile')

    def get_object(self, queryset=None):
        # Возвращает текущего пользователя
        return self.request.user
class CustomLoginView(LoginView):
    template_name = 'auth_app/login.jinja'
    redirect_authenticated_user = True

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('tickets:home')

class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'auth_app/signup.jinja'