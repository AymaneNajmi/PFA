from rest_framework import serializers
from .models import Conteneur
from .utils_security import contains_sqli, sanitize_str


class ConteneurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conteneur
        fields = "__all__"

    def validate(self, data):
        # sanitize and check each string value
        for key, value in list(data.items()):
            if isinstance(value, str):
                v = sanitize_str(value)
                if contains_sqli(v):
                    raise serializers.ValidationError({key: "Contenu non autorisé détecté."})
                data[key] = v
        # enforce conteneur number constraints
        num = data.get('numero_conteneur')
        if not num:
            raise serializers.ValidationError({'numero_conteneur': 'Le numéro de conteneur est requis.'})
        if len(num) > 20:
            raise serializers.ValidationError({'numero_conteneur': 'Numéro trop long.'})
        return data

