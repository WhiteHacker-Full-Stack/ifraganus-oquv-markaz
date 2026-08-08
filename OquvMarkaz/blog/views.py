from django.shortcuts import render
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import *
from rest_framework.viewsets import ModelViewSet
# Create your views here.

class FilialViewSet(ModelViewSet):
    queryset = Filial.objects.all()
    serializer_class = FilialSerializer

class XonaViewSet(ModelViewSet):
    queryset = Xona.objects.all()
    serializer_class = XonaSerializer

class KursViewSet(ModelViewSet):
    queryset = Kurs.objects.all()
    serializer_class = KursSerializer

class XodimViewSet(ModelViewSet):
    queryset = Xodim.objects.all()
    serializer_class = XodimSerializer

class TalabaViewSet(ModelViewSet):
    queryset = Talaba.objects.all()
    serializer_class = TalabaSerializer

class OtaOnaViewSet(ModelViewSet):
    queryset = OtaOna.objects.all()
    serializer_class = OtaOnaSerializer

class GuruhViewSet(ModelViewSet):
    queryset = Guruh.objects.all()
    serializer_class = GuruhSerializer

class TalabaGuruhViewSet(ModelViewSet):
    queryset = TalabaGuruh.objects.all()
    serializer_class = TalabaGuruhSerializer

class DavomatViewSet(ModelViewSet):
    queryset = Davomat.objects.all()
    serializer_class = DavomatSerializer

class MaterialViewSet(ModelViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer

class TestViewSet(ModelViewSet):
    queryset = Test.objects.all()
    serializer_class = TestSerializer

class IshHaqqiHisobiViewSet(ModelViewSet):
    queryset = IshHaqqiHisobi.objects.all()
    serializer_class = IshHaqqiHisobiSerializer

class XarajatViewSet(ModelViewSet):
    queryset = Xarajat.objects.all()
    serializer_class = XarajatSerializer

class QarzViewSet(ModelViewSet):
    queryset = Qarz.objects.all()
    serializer_class = QarzSerializer

class XarajatTurkumViewSet(ModelViewSet):
    queryset = XarajatTurkum.objects.all()
    serializer_class = XarajatTurkumSerializer

class TolovViewSet(ModelViewSet):
    queryset = Tolov.objects.all()
    serializer_class = TolovSerializer


class XonaVaqti(APIView):
    def get(self, request, id):
        xona = Xona.objects.get(id=id)
        guruhlar = Guruh.objects.filter(xona=xona)
        toq = []
        juft = []
        har_kuni = []

        for x in guruhlar:
            if x.kunlar == 'toq':
                toq.append(x.dars_boshlanish_vaqti)
                toq.append(x.dars_tugash_vaqti)
            elif x.kunlar == 'juft':
                juft.append(x.dars_boshlanish_vaqti)
                juft.append(x.dars_tugash_vaqti)
            elif x.kunlar == 'har_kuni':
                har_kuni.append(x.dars_boshlanish_vaqti)
                har_kuni.append(x.dars_tugash_vaqti)
        toq.sort()
        juft.sort()
        har_kuni.sort()
        if len(toq) == 0:
            toq.append("ish tugash vaqtigacha")
        if len(juft) == 0:
            juft.append("ish tugash vaqtigacha")
        if len(har_kuni) == 0:
            har_kuni.append("ish tugash vaqtigacha")
        output = {
            "toq": [{"bosh": "ish boshlang'ich vaqt", "gacha_bosh": toq[0] if len(toq)==0 else "ish tugash vaqtigacha"}],
            "juft": [{"bosh": "ish boshlang'ich vaqt", "gacha_bosh": juft[0] if len(juft)==0 else "ish tugash vaqtigacha"}],
            "har_kuni": [{"bosh": "ish boshlang'ich vaqt", "gacha_bosh": har_kuni[0] if len(har_kuni)==0 else "ish tugash vaqtigacha"}],
        }
        for i in range(1, len(toq), 2):
            try:
                output["toq"].append({"bosh": toq[i],"gacha_bosh": toq[i+1]})
            except:
                output["toq"].append({"bosh": toq[i], "gacha_bosh": "ish tugash vaqtigacha"})
        for i in range(1, len(juft), 2):
            try:
                output["juft"].append({"bosh": juft[i],"gacha_bosh": juft[i+1]})
            except:
                output["juft"].append({"bosh": juft[i], "gacha_bosh": "ish tugash vaqtigacha"})
        for i in range(1, len(har_kuni), 2):
            try:
                output["har_kuni"].append({"bosh": har_kuni[i],"gacha_bosh": har_kuni[i+1]})
            except:
                output["har_kuni"].append({"bosh": har_kuni[i], "gacha_bosh": "ish tugash vaqtigacha"})

        print(toq," maaaaaanaaaaaaaaa")
        serializer = GuruhSerializer(guruhlar, many=True)
        return Response(output)

class XarajatInfo(APIView):
    def post(self, request):
            response = {}

            sanadan = request.data.get("sanadan")
            sanagacha = request.data.get("sanagacha")
            xarajatlar = Xarajat.objects.all()
            umumiy_xarajat = XarajatTurkum.objects.all()
            response['umumiy_xarajatlar'] = XarajatTurkumSerializer(umumiy_xarajat, many=True).data

            dan_gacha = Xarajat.objects.filter(sanasi__gte=sanadan, sanasi__lte=sanagacha)
            serializer = XarajatSerializer(dan_gacha, many=True)
            response['dan_gacha'] = serializer.data

            dan_gacha_narx = 0
            for x in dan_gacha:
                dan_gacha_narx += x.summa
            response['dan_gacha_narx'] = {}
            response['dan_gacha_narx']['umumiy_summa'] = dan_gacha_narx
            dan_gacha_umumiy = {}
            for x in umumiy_xarajat:
                dan_gacha_umumiy[x.name] = 0
                for y in dan_gacha:
                    if y.turkum.name == x.name:
                        dan_gacha_umumiy[x.name] += y.summa
            response['dan_gacha_umumiy'] = dan_gacha_umumiy
            for y,x in dan_gacha_umumiy.items():
                try:
                    response['dan_gacha_narx'][y] = str(round(x/dan_gacha_narx*100, 1))+"%"
                except:
                    response['dan_gacha_narx'][y] = ""

            return Response(response)

            xarajatlar = Xarajat.objects.filter(turkum=umumiy_xarajat.id)
            serializer = XarajatSerializer(xarajatlar, many=True)
            return Response(serializer.data)


class MoliyaView(APIView):
    def post(self, request):
            response = {}
            sanadan = request.data.get("sanadan")
            sanagacha = request.data.get("sanagacha")
            dan_gacha = Xarajat.objects.filter(sanasi__gte=sanadan, sanasi__lte=sanagacha)
            dan_gacha_sarf = 0
            for x in dan_gacha:
                dan_gacha_sarf += x.summa
            response["umumiy_sarf"] = dan_gacha_sarf
            dan_gacha_tolov = Tolov.objects.filter(sana__gte=sanadan, sana__lte=sanagacha)
            dan_gacha_tolov_narx = 0
            for x in dan_gacha_tolov:
                dan_gacha_tolov_narx += x.miqdor
            response["umumiy_daromad"] = dan_gacha_tolov_narx
            response["umumiy_foyda"] = dan_gacha_tolov_narx - dan_gacha_sarf
            qarzlar = Qarz.objects.filter(sanasi__gte=sanadan, sanasi__lte=sanagacha)
            qarzlar_narx = 0
            for x in qarzlar:
                if not x.qaytardi_mi:
                    qarzlar_narx += x.summa
            response["umumiy_qarz"] = qarzlar_narx
            response["qarzdan_qolgan_pul"] = dan_gacha_tolov_narx - qarzlar_narx
            return Response(response)






