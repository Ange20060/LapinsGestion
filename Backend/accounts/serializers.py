import re

from rest_framework import serializers

class PinValidationMixin:
  def validate_pin(self, value):
        if not re.fullmatch(r'[0-9]{6}', value or ""):
            raise serializers.ValidationError("Le code PIN doit être composé uniquement de 6 chiffres.")
        return value

class SetupSerializer(serializers.Serializer, PinValidationMixin):
  pin = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)
  pin_confirmation = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)

  def validate(self, attrs):
    self.validate_pin(attrs['pin'])
    self.validate_pin(attrs['pin_confirmation'])
    if attrs['pin'] != attrs['pin_confirmation']:
      raise serializers.ValidationError({"pin_confirmation": "Les PIN ne correspondent pas."})
    return attrs

class SetPinSerializer(serializers.Serializer, PinValidationMixin):
  pin = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)
  confirmation = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)

  def validate(self, attrs):
    self.validate_pin(attrs['pin'])
    self.validate_pin(attrs['confirmation'])

    if attrs['pin'] != attrs['confirmation']:
      raise serializers.ValidationError({"confirmation": "Les PIN et confirmation ne correspondent pas."})
    return attrs

class loginSerializer(serializers.Serializer, PinValidationMixin):
  pin = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)

  def validate_pin(self, value):
    return super().validate_pin(value)

class ChangePinSerializer(serializers.Serializer, PinValidationMixin):
  current_pin = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)
  new_pin = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)
  new_confirmation = serializers.CharField(min_length=6,max_length=6,write_only=True,trim_whitespace=False,required=True)

  def validate(self, attrs):
    self.validate_pin(attrs['current_pin'])
    self.validate_pin(attrs['new_pin'])
    self.validate_pin(attrs['new_confirmation'])


    if attrs['new_pin'] != attrs['new_confirmation']:
      raise serializers.ValidationError({"new_confirmation": "Les PIN et confirmation ne correspondent pas."})

    if attrs['current_pin'] == attrs['new_pin']:
      raise serializers.ValidationError({"new_pin": "Le nouveau code PIN doit être différent de l'ancien."})
    return attrs
