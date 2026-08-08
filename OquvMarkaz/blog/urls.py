from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import *
router = DefaultRouter()
router.register(r'filiallar', FilialViewSet)
router.register(r'xonalar', XonaViewSet)
router.register(r'kurslar', KursViewSet)
router.register(r'xodimlar', XodimViewSet)
router.register(r'talabalar', TalabaViewSet)
router.register(r'ota-onalar', OtaOnaViewSet)
router.register(r'guruhlar', GuruhViewSet)
router.register(r'talaba-guruhlar', TalabaGuruhViewSet)
router.register(r'davomatlar', DavomatViewSet)
router.register(r'materiallar', MaterialViewSet)
router.register(r'testlar', TestViewSet)
router.register(r'ish-haqqi-hisoblari', IshHaqqiHisobiViewSet)
router.register(r'xarajatlar', XarajatViewSet)
router.register(r'qarzlar', QarzViewSet)
router.register(r'xarajat_turkumlar', XarajatTurkumViewSet)
router.register(r'tolovlar', TolovViewSet)

urlpatterns = [
    path('', include(router.urls)),

    path('xona-vaqti/<int:id>/', XonaVaqti.as_view()),
    path('xarajat_info/', XarajatInfo.as_view()),
    path('moliya_info/', MoliyaView.as_view())
]
