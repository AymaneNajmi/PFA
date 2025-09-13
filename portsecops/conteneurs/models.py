from django.db import models
from django.conf import settings
from django.utils import timezone


class Conteneur(models.Model):
    numero_conteneur = models.CharField(max_length=20, unique=True)
    type_conteneur = models.CharField(max_length=50)
    poids_vide = models.DecimalField(max_digits=10, decimal_places=2)
    poids_sature = models.DecimalField(max_digits=10, decimal_places=2)
    statut = models.CharField(
        max_length=30,
        choices=[
            ("EN_ATTENTE", "En attente"),
            ("EN_TRANSIT", "En transit"),
            ("ARRIVE", "Arrivé"),
        ],
    )
    nom_entreprise = models.CharField(max_length=100)
    port_depart = models.CharField(max_length=100)
    port_arrivee = models.CharField(max_length=100)
    emplacement_terminal = models.CharField(max_length=50)

    sensitive = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.numero_conteneur} ({self.nom_entreprise})"


class Actor(models.Model):
    """User actor profile with role-based access.

    Roles:
      - USER: basic public user (only access home)
      - EMPLOYER: can add/modify/delete conteneurs
      - ADMIN: can manage employers and view audit logs
    """
    ROLE_USER = 'USER'
    ROLE_EMPLOYER = 'EMPLOYER'
    ROLE_ADMIN = 'ADMIN'

    ROLE_CHOICES = [
        (ROLE_USER, 'User'),
        (ROLE_EMPLOYER, 'Employer'),
        (ROLE_ADMIN, 'Admin'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=120, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)
    created_at = models.DateTimeField(default=timezone.now)

    # employer-specific
    employer_number = models.CharField(max_length=50, unique=True, null=True, blank=True)
    secret_code = models.CharField(max_length=128, null=True, blank=True)

    def __str__(self):
        return self.display_name or str(self.user)

    def is_admin(self):
        return self.role == self.ROLE_ADMIN

    def is_employer(self):
        return self.role == self.ROLE_EMPLOYER

    def rotate_secret_code(self):
        import secrets
        new = secrets.token_urlsafe(32)
        self.secret_code = new
        self.save(update_fields=['secret_code'])


class AuditLog(models.Model):
    """Audit log for create/update/delete operations and suspicious events.

    Store minimal structured info to allow traceability in case of attack.
    """
    ACTION_CHOICES = [
        ("CREATE", "CREATE"),
        ("UPDATE", "UPDATE"),
        ("DELETE", "DELETE"),
        ("SUSPICIOUS", "SUSPICIOUS"),
        ("AUTH", "AUTH"),
    ]

    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    operator = models.ForeignKey('conteneurs.Actor', null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=200, blank=True)
    object_pk = models.CharField(max_length=200, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    description = models.TextField(blank=True)
    extra = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.action} {self.model_name} {self.object_pk} by {self.actor} at {self.timestamp}"


def audit_log(actor_user, operator_actor, action, model_name, object_pk, description=None, extra=None, ip=None):
    AuditLog.objects.create(
        actor=actor_user if actor_user and hasattr(actor_user, 'pk') else None,
        operator=operator_actor if operator_actor else None,
        action=action,
        model_name=model_name,
        object_pk=str(object_pk),
        ip_address=ip,
        description=description or '',
        extra=extra or {},
    )
