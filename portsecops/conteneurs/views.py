from django.shortcuts import render
from django.shortcuts import render, get_object_or_404, redirect
from django.views import generic
from django.urls import reverse_lazy
from .models import Conteneur, audit_log
from .forms import ConteneurForm, SignupForm
from .models import Actor

# REST
from rest_framework import viewsets, filters, permissions
from .serializers import ConteneurSerializer
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

from django.core.exceptions import PermissionDenied



class ConteneurListView(generic.ListView):
	model = Conteneur
	template_name = "conteneurs/list.html"
	context_object_name = "conteneurs"


class ConteneurDetailView(generic.DetailView):
	model = Conteneur
	template_name = "conteneurs/detail.html"
	context_object_name = "conteneur"


class ConteneurCreateView(generic.CreateView):
	model = Conteneur
	form_class = ConteneurForm
	template_name = "conteneurs/form.html"
	success_url = reverse_lazy("conteneurs:list")

	@method_decorator(login_required)
	def dispatch(self, request, *args, **kwargs):
		# only employers or admins can create
		try:
			actor = request.user.actor
		except Exception:
			actor = None
		if not actor or not (actor.is_employer() or actor.is_admin()):
			raise PermissionDenied()
		return super().dispatch(request, *args, **kwargs)

	def form_valid(self, form):
		self.object = form.save()
		user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
		actor = getattr(self.request.user, 'actor', None) if user else None
		ip = self.request.META.get('REMOTE_ADDR')
		audit_log(user, actor, 'UPDATE', 'Conteneur', self.object.pk, description=f'UPDATE {self.object.numero_conteneur}', extra={'numero_conteneur': self.object.numero_conteneur}, ip=ip)
		return super().form_valid(form)

	def form_valid(self, form):
		self.object = form.save()
		# log audit
		user = self.request.user if hasattr(self.request, 'user') and self.request.user.is_authenticated else None
		actor = getattr(self.request.user, 'actor', None) if user else None
		ip = self.request.META.get('REMOTE_ADDR')
		audit_log(user, actor, 'CREATE', 'Conteneur', self.object.pk, description=f'CREATE {self.object.numero_conteneur}', extra={'numero_conteneur': self.object.numero_conteneur}, ip=ip)
		return super().form_valid(form)


class ConteneurUpdateView(generic.UpdateView):
	model = Conteneur
	form_class = ConteneurForm
	template_name = "conteneurs/form.html"
	success_url = reverse_lazy("conteneurs:list")

	@method_decorator(login_required)
	def dispatch(self, request, *args, **kwargs):
		try:
			actor = request.user.actor
		except Exception:
			actor = None
		if not actor or not (actor.is_employer() or actor.is_admin()):
			raise PermissionDenied()
		return super().dispatch(request, *args, **kwargs)

	def delete(self, request, *args, **kwargs):
		self.object = self.get_object()
		pk = self.object.pk
		numero = self.object.numero_conteneur
		user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
		actor = getattr(request.user, 'actor', None) if user else None
		ip = request.META.get('REMOTE_ADDR')
		response = super().delete(request, *args, **kwargs)
		audit_log(user, actor, 'DELETE', 'Conteneur', pk, description=f'DELETE {numero}', extra={'numero_conteneur': numero}, ip=ip)
		return response



class ConteneurDeleteView(generic.DeleteView):
	model = Conteneur
	template_name = "conteneurs/confirm_delete.html"
	success_url = reverse_lazy("conteneurs:list")

	@method_decorator(login_required)
	def dispatch(self, request, *args, **kwargs):
		try:
			actor = request.user.actor
		except Exception:
			actor = None
		if not actor or not (actor.is_employer() or actor.is_admin()):
			raise PermissionDenied()
		return super().dispatch(request, *args, **kwargs)


class ConteneurViewSet(viewsets.ModelViewSet):
	"""API endpoint for Conteneur. Uses ORM and serializers to avoid raw SQL.

	Security: only read/create/update/delete through Django ORM and serializer
	validation. Filtering is limited and sanitized by DRF filters.
	"""
	queryset = Conteneur.objects.all()
	serializer_class = ConteneurSerializer
	permission_classes = [permissions.IsAuthenticatedOrReadOnly]
	filter_backends = [filters.SearchFilter, filters.OrderingFilter]
	search_fields = ["numero_conteneur", "nom_entreprise", "port_depart", "port_arrivee"]

	# avoid allowing dangerous query side-effects
	def get_queryset(self):
		qs = super().get_queryset()
		# enforce a maximum result set in API to mitigate data exposure
		return qs[:1000]


def home(request):
	return render(request, "conteneurs/home.html")


def signup_view(request):
	if request.method == 'POST':
		form = SignupForm(request.POST)
		if form.is_valid():
			user = form.save()
			login(request, user)
			return redirect('conteneurs:home')
	else:
		form = SignupForm()
	return render(request, 'conteneurs/signup.html', {'form': form})


def login_view(request):
	if request.method == 'POST':
		form = AuthenticationForm(request, data=request.POST)
		if form.is_valid():
			user = form.get_user()
			login(request, user)
			return redirect('conteneurs:home')
	else:
		form = AuthenticationForm()
	return render(request, 'conteneurs/login.html', {'form': form})


def logout_view(request):
	logout(request)
	return redirect('conteneurs:home')

