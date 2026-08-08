from datetime import datetime, timedelta

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import *
import re

class FilialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Filial
        fields = '__all__'

    def validate(self, data):
        if not re.fullmatch(r'\+998\d{9}',data['telefon']):
            raise ValidationError("Telefon raqami noto'g'ri")
        return data




class XonaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Xona
        fields = '__all__'




class KursSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kurs
        fields = '__all__'

    def validate(self,data):
        if data['narxi'] < 0:
            raise ValidationError("Narx noto'g'ri")
        return data

        


class XodimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Xodim
        fields = '__all__'


class TalabaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Talaba
        fields = '__all__'


class OtaOnaSerializer(serializers.ModelSerializer):
    class Meta:
        model = OtaOna
        fields = '__all__'


class GuruhSerializer(serializers.ModelSerializer):
    class Meta:
        model = Guruh
        fields = '__all__'

    def validate(self, data):
        kurs = data['kurs']
        boshlanish = data['dars_boshlanish_vaqti']
        tugash = data['dars_tugash_vaqti']

        if kurs and boshlanish and tugash:
            # Kurs davomiyligi (timedelta)
            kurs_davomiyligi = kurs.dars_davomiyligi

            # Boshlanish va tugashni datetime qilib olish
            boshlanish_dt = datetime.combine(datetime.today(), boshlanish)
            tugash_dt = datetime.combine(datetime.today(), tugash)

            # Agar tugash vaqti boshlanishdan oldin bo‘lsa → ertasi kun
            if tugash_dt < boshlanish_dt:
                tugash_dt += timedelta(days=1)

            # Guruh davomiyligi
            guruh_davomiyligi = tugash_dt - boshlanish_dt

            # Agar kurs davomiyligidan kichik bo‘lsa — xato
            if guruh_davomiyligi < kurs_davomiyligi:
                raise serializers.ValidationError(
                    f"Dars davomiyligi juda qisqa! Kurs davomiyligi {kurs_davomiyligi}, "
                    f"siz esa {guruh_davomiyligi} kiritdingiz."
                )
        xona = data['xona']
        guruhlar = Guruh.objects.filter(xona=xona)
        guruhlar = guruhlar.filter(kunlar = data['kunlar'])
        k = True
        for x in guruhlar:
            if x.dars_boshlanish_vaqti < boshlanish and x.dars_tugash_vaqti > boshlanish or x.dars_boshlanish_vaqti < tugash and x.dars_tugash_vaqti > tugash:
                k = False

        if not k:
            raise ValidationError("bu xona bu vaqtda bosh emas")




        return data


    def create(self, validated_data):
        instance = Guruh.objects.create(**validated_data)
        instance.save()
        return instance


class TalabaGuruhSerializer(serializers.ModelSerializer):
    class Meta:
        model = TalabaGuruh
        fields = ['talaba', 'guruh', 'boshlanish_sanasi', 'status', 'chegirma', 'izoh','balans']

    def update(self, instance, validated_data):
        instance.talaba = validated_data.get('talaba', instance.talaba)
        instance.guruh = validated_data.get('guruh', instance.guruh)
        instance.boshlanish_sanasi = validated_data.get('boshlanish_sanasi', instance.boshlanish_sanasi)
        instance.izoh = validated_data.get('izoh', instance.izoh)
        instance.chegirma = validated_data.get('chegirma', instance.chegirma)

        status = validated_data.get('status', instance.status)
        if status == 'aktiv' and instance.status != 'aktiv' :
            instance.balans = instance.guruh.kurs.narxi*-1
            instance.status = status
        instance.save()
        return instance

    def create(self, validated_data):
        instance = TalabaGuruh.objects.create(**validated_data)
        instance.status = 'sinov'
        instance.balans = 0
        instance.save()
        instance.talaba.status = 'student'
        instance.talaba.save()
        return instance


class DavomatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Davomat
        fields = '__all__'


class TolovSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tolov
        fields = '__all__'

    def create(self, validated_data):
        instance = Tolov.objects.create(**validated_data)
        instance.talaba.balans += instance.miqdor
        instance.talaba.save()
        return instance



class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = '__all__'


class TestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Test
        fields = '__all__'


class IshHaqqiHisobiSerializer(serializers.ModelSerializer):
    class Meta:
        model = IshHaqqiHisobi
        fields = '__all__'


class XarajatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Xarajat
        fields = '__all__'

    def validate(self, data):
        if data['summa'] < 0:
            raise ValidationError("Summa manfiy bo'lishi mumkin emas")
        return data

    def create(self, validsated_data):
        instance = Xarajat.objects.create(**validsated_data)
        instance.turkum.umumiy_narx += instance.summa
        instance.turkum.save()
        instance.save()

        return instance



class QarzSerializer(serializers.ModelSerializer):
    class Meta:
        model = Qarz
        fields = '__all__'


class XarajatTurkumSerializer(serializers.ModelSerializer):
    class Meta:
        model = XarajatTurkum
        fields = '__all__'

