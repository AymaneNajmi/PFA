from django.contrib import admin
from .models import Conteneur, Actor, AuditLog


@admin.register(Conteneur)
class ConteneurAdmin(admin.ModelAdmin):
	list_display = ('numero_conteneur', 'nom_entreprise', 'statut', 'port_depart', 'port_arrivee')
	search_fields = ('numero_conteneur', 'nom_entreprise')


@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
	list_display = ('display_name', 'user', 'role', 'created_at')
	search_fields = ('display_name', 'user__username')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
	list_display = ('action', 'model_name', 'object_pk', 'actor', 'timestamp')
	search_fields = ('model_name', 'object_pk', 'description')
	readonly_fields = ('timestamp',)
